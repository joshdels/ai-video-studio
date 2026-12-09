"""resolve.py -- drive DaVinci Resolve from the studio pipeline.

Per AGENTS.md we don't build a custom editor; DaVinci Resolve is the edit
surface. This module is a thin, defensive wrapper over
Resolve's own Python scripting API (DaVinci Resolve 18+/20.x). It:

* locates and loads the Resolve scripting module WITHOUT requiring the user to
  set ``RESOLVE_SCRIPT_*`` by hand -- we discover the standard install paths
  (overridable via the same env vars, or ``[tool.videostudio.resolve]``);
* connects to a RUNNING Resolve instance (scripting needs the app open);
* builds a timeline for a project straight from the pipeline output: the tight,
  silence-trimmed master on V1, the segment ``.srt`` imported as a NATIVE,
  EDITABLE subtitle track (text already in Resolve -- not burned in), and any
  music / SFX in ``assets/`` on their own audio tracks;
* exposes small, composable actions (import, append, trim, subtitles, audio,
  render) that the MCP server (:mod:`videostudio.resolve_mcp`) turns into
  conversational edits -- so you open the project and *talk to it*.

Nothing here is hard-coded: paths, extensions and defaults come from
:data:`videostudio.config.CONFIG`.
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

from .common import ffprobe_json, info, step, warn
from .config import CONFIG

# ---------------------------------------------------------------------------
# Locating the Resolve scripting API (no manual env setup required)
# ---------------------------------------------------------------------------
# Standard, documented install locations per OS (README.txt in the Scripting
# Developer folder). Env vars win; then config; then these.
_API_CANDIDATES = {
    "win32": [
        r"%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting",
    ],
    "darwin": [
        "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting",
    ],
    "linux": [
        "/opt/resolve/Developer/Scripting",
        "/home/resolve/Developer/Scripting",
    ],
}
_LIB_CANDIDATES = {
    "win32": [
        r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll",
    ],
    "darwin": [
        "/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so",
    ],
    "linux": [
        "/opt/resolve/libs/Fusion/fusionscript.so",
        "/opt/resolve/Developer/Scripting/fusionscript.so",
    ],
}


def _platform() -> str:
    p = sys.platform
    if p.startswith("linux"):
        return "linux"
    return p  # win32 / darwin


def _resolve_cfg() -> dict:
    """``[tool.videostudio.resolve]`` block, if present (optional)."""
    try:
        import tomllib
        py = CONFIG.root / "pyproject.toml"
        with open(py, "rb") as f:
            data = tomllib.load(f)
        return data.get("tool", {}).get("videostudio", {}).get("resolve", {}) or {}
    except Exception:
        return {}


def _first_existing(paths: list[str]) -> str | None:
    for raw in paths:
        p = Path(os.path.expandvars(raw))
        if p.exists():
            return str(p)
    return None


def _configure_scripting_env() -> tuple[str, str]:
    """Ensure RESOLVE_SCRIPT_API / RESOLVE_SCRIPT_LIB / PYTHONPATH are set.

    Returns the (api_dir, lib_path) in effect. Raises if they can't be found.
    """
    cfg = _resolve_cfg()
    plat = _platform()

    api = (os.environ.get("RESOLVE_SCRIPT_API")
           or cfg.get("script_api")
           or _first_existing(_API_CANDIDATES.get(plat, [])))
    lib = (os.environ.get("RESOLVE_SCRIPT_LIB")
           or cfg.get("script_lib")
           or _first_existing(_LIB_CANDIDATES.get(plat, [])))

    if not api or not Path(os.path.expandvars(api)).exists():
        raise ResolveError(
            "Could not find the DaVinci Resolve scripting API folder. Set "
            "RESOLVE_SCRIPT_API or [tool.videostudio.resolve].script_api.")
    if not lib or not Path(os.path.expandvars(lib)).exists():
        raise ResolveError(
            "Could not find fusionscript (the Resolve scripting library). Set "
            "RESOLVE_SCRIPT_LIB or [tool.videostudio.resolve].script_lib.")

    api = os.path.expandvars(api)
    lib = os.path.expandvars(lib)
    os.environ["RESOLVE_SCRIPT_API"] = api
    os.environ["RESOLVE_SCRIPT_LIB"] = lib
    modules = str(Path(api) / "Modules")
    if modules not in sys.path:
        sys.path.insert(0, modules)
    return api, lib


class ResolveError(RuntimeError):
    """Raised when Resolve can't be reached or an action fails."""


# ---------------------------------------------------------------------------
# Connection
# ---------------------------------------------------------------------------
def connect():
    """Return the live ``Resolve`` scripting object, or raise ResolveError.

    DaVinci Resolve must be running, with scripting enabled
    (Preferences > System > General > External scripting using = Local).
    """
    _configure_scripting_env()
    try:
        import DaVinciResolveScript as dvr  # type: ignore
    except Exception as exc:  # pragma: no cover - import depends on the host
        raise ResolveError(
            "Failed to import the Resolve scripting module. Is DaVinci Resolve "
            f"installed? Underlying error: {exc}") from exc

    resolve = dvr.scriptapp("Resolve")
    if resolve is None:
        raise ResolveError(
            "DaVinci Resolve is not running (or scripting is disabled). Open "
            "Resolve, then set Preferences > System > General > 'External "
            "scripting using' to Local, and try again.")
    return resolve


# ---------------------------------------------------------------------------
# Session -- a small facade over Resolve's object graph
# ---------------------------------------------------------------------------
@dataclass
class Session:
    resolve: object
    pm: object        # ProjectManager
    project: object   # current Project

    # -- project ----------------------------------------------------------
    @classmethod
    def open(cls, project_name: str) -> "Session":
        resolve = connect()
        pm = resolve.GetProjectManager()
        proj = pm.LoadProject(project_name) or pm.CreateProject(project_name)
        if proj is None:
            # fall back to whatever is already open
            proj = pm.GetCurrentProject()
        if proj is None:
            raise ResolveError(f"Could not open or create project {project_name!r}.")
        return cls(resolve=resolve, pm=pm, project=proj)

    @property
    def media_pool(self):
        return self.project.GetMediaPool()

    def set_frame_rate(self, fps: float) -> None:
        # Must be set before the first timeline is created to take effect.
        self.project.SetSetting("timelineFrameRate", str(round(float(fps), 3)))

    def set_resolution(self, w: int, h: int) -> None:
        self.project.SetSetting("timelineResolutionWidth", str(int(w)))
        self.project.SetSetting("timelineResolutionHeight", str(int(h)))

    # -- media ------------------------------------------------------------
    def import_media(self, paths: list[Path]) -> list:
        items = self.media_pool.ImportMedia([str(Path(p)) for p in paths])
        return items or []

    # -- timeline ---------------------------------------------------------
    def create_timeline(self, name: str, clip) -> object:
        tl = self.media_pool.CreateTimelineFromClips(name, [clip])
        if tl is None:
            raise ResolveError(f"Resolve refused to create timeline {name!r}.")
        return tl

    def current_timeline(self):
        tl = self.project.GetCurrentTimeline()
        if tl is None:
            raise ResolveError("No timeline is open in Resolve.")
        return tl

    def append_audio(self, item) -> bool:
        """Append a media-pool item onto a new/next audio track."""
        res = self.media_pool.AppendToTimeline([
            {"mediaPoolItem": item, "mediaType": 2},  # 2 = audio only
        ])
        return bool(res)

    def import_subtitles(self, srt: Path) -> bool:
        tl = self.current_timeline()
        fn = getattr(tl, "ImportSubtitlesFromFile", None)
        if fn is None:
            warn("This Resolve build lacks ImportSubtitlesFromFile; "
                 "skipping the editable subtitle track.")
            return False
        return bool(fn(str(Path(srt))))

    def go_to_page(self, page: str = "edit") -> None:
        try:
            self.resolve.OpenPage(page)
        except Exception:
            pass

    # -- render -----------------------------------------------------------
    def render(self, out_dir: Path, name: str, preset: str = "H.264 Master") -> bool:
        self.project.SetRenderSettings({
            "TargetDir": str(Path(out_dir)),
            "CustomName": name,
        })
        try:
            self.project.LoadRenderPreset(preset)
        except Exception:
            pass
        self.project.AddRenderJob()
        return bool(self.project.StartRendering())


# ---------------------------------------------------------------------------
# Picking pipeline artifacts for a project
# ---------------------------------------------------------------------------
def _pick_master(pdir: Path) -> Path | None:
    edits = pdir / "edits"
    if not edits.is_dir():
        return None
    vids = [p for p in edits.iterdir()
            if p.is_file() and p.suffix.lower() in CONFIG.video_exts]
    if not vids:
        return None
    # prefer the tight (silence-trimmed) master
    tight = [p for p in vids if ".tight" in p.name]
    pool = tight or vids
    return max(pool, key=lambda p: p.stat().st_mtime)


def _pick_srt(pdir: Path, master: Path) -> Path | None:
    tdir = pdir / "transcripts"
    if not tdir.is_dir():
        return None
    # master is "<base>.tight.mp4"; the srt is "<base>.srt"
    stem = master.stem
    if stem.endswith(".tight"):
        stem = stem[: -len(".tight")]
    cand = tdir / f"{stem}.srt"
    if cand.is_file():
        return cand
    srts = sorted(tdir.glob("*.srt"), key=lambda p: p.stat().st_mtime)
    return srts[-1] if srts else None


def _audio_assets(pdir: Path, subfolder: str) -> list[Path]:
    d = pdir / "assets" / subfolder
    if not d.is_dir():
        return []
    return sorted(p for p in d.iterdir()
                  if p.is_file() and p.suffix.lower() in CONFIG.audio_exts)


def _video_profile(video: Path) -> dict:
    meta = ffprobe_json(video)
    v = next((s for s in meta.get("streams", [])
              if s.get("codec_type") == "video"), {})
    w, h = int(v.get("width", 1920)), int(v.get("height", 1080))
    fr = v.get("avg_frame_rate", "30/1")
    try:
        num, den = (int(x) for x in fr.split("/"))
        fps = (num / den) if den else 30.0
    except (ValueError, ZeroDivisionError):
        fps = 30.0
    return {"w": w, "h": h, "fps": round(fps, 3)}


# ---------------------------------------------------------------------------
# The build: pipeline output -> an openable Resolve timeline
# ---------------------------------------------------------------------------
def build_timeline(project_name: str, pdir: Path, *,
                   timeline_name: str | None = None) -> dict:
    """Assemble a Resolve timeline for *project_name* from pipeline output.

    Returns a summary dict. Resolve must be running.
    """
    master = _pick_master(pdir)
    if master is None:
        raise ResolveError(
            f"No cut found in {CONFIG.rel(pdir / 'edits')}. Run "
            f"'uv run produce edit {project_name}' first.")
    srt = _pick_srt(pdir, master)
    music = _audio_assets(pdir, "music")
    sfx = _audio_assets(pdir, "sfx")
    prof = _video_profile(master)
    tl_name = timeline_name or f"{project_name} (studio cut)"

    step(f"Building Resolve timeline '{tl_name}'")
    sess = Session.open(project_name)
    sess.set_frame_rate(prof["fps"])
    sess.set_resolution(prof["w"], prof["h"])

    info(f"importing master: {CONFIG.rel(master)}")
    items = sess.import_media([master])
    if not items:
        raise ResolveError(f"Resolve could not import {master}.")
    sess.create_timeline(tl_name, items[0])

    subs_ok = False
    if srt is not None:
        info(f"importing editable captions: {CONFIG.rel(srt)}")
        subs_ok = sess.import_subtitles(srt)

    tracks_added = 0
    for label, files in (("music", music), ("sfx", sfx)):
        for f in files:
            audio_items = sess.import_media([f])
            if audio_items and sess.append_audio(audio_items[0]):
                tracks_added += 1
                info(f"added {label}: {CONFIG.rel(f)}")

    sess.go_to_page("edit")
    step("Resolve timeline ready -- switch to Resolve to edit")

    return {
        "project": project_name,
        "timeline": tl_name,
        "master": CONFIG.rel(master),
        "subtitles": CONFIG.rel(srt) if srt else None,
        "subtitles_imported": subs_ok,
        "audio_clips_added": tracks_added,
        "fps": prof["fps"],
        "resolution": f"{prof['w']}x{prof['h']}",
    }


# ---------------------------------------------------------------------------
# CLI entrypoint (also wired into `produce resolve`)
# ---------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> None:
    import argparse

    from .common import fail, require_project

    ap = argparse.ArgumentParser(
        prog="resolve-build",
        description="Build a DaVinci Resolve timeline from a studio project.")
    ap.add_argument("name", help="studio project name")
    ap.add_argument("--timeline", default=None, help="timeline name override")
    args = ap.parse_args(argv)

    pdir = require_project(args.name)
    try:
        summary = build_timeline(args.name, pdir, timeline_name=args.timeline)
    except ResolveError as exc:
        fail(str(exc))
    else:
        for k, v in summary.items():
            info(f"  {k}: {v}")


if __name__ == "__main__":
    main()

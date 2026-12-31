"""studio.py -- Remotion is the edit/render surface.

Instead of handing the cut to an external editor, we feed it straight into a
Remotion composition. The Python side only *prepares* the inputs and *drives*
the render; all compositing (background video, word-level captions, branded
overlays, intro/outro, music) happens inside Remotion.

Two steps:

* :func:`build_studio` -- stage the cut + captions + brand + overlays into the
  Remotion project (``remotion/public/<project>/`` for media, a single
  ``remotion/props/<project>.json`` for everything else). After this you can
  preview live with ``npm start`` (Remotion Studio) in ``remotion/``.
* :func:`render_studio` -- run ``npx remotion render`` on the ``StudioVideo``
  composition and drop a finished ``output/<base>.FINAL.mp4`` in the project.

Nothing here is hard-coded: paths, the composition name and codec all come from
:data:`videostudio.config.CONFIG`.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from .common import (ffprobe_json, info, media_duration, read_json, run, step,
                     warn, write_json)
from .config import CONFIG


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _npx() -> str:
    exe = shutil.which("npx") or shutil.which("npx.cmd")
    if exe:
        return exe
    from .common import fail
    fail("'npx' was not found on your PATH. Install Node.js (see docs/SETUP.md),\n"
         "then run 'npm install' inside the remotion/ folder.")
    return ""  # unreachable


def _video_geometry(video: Path) -> tuple[int, int, int, int]:
    """Return (width, height, fps, durationInFrames) for *video*."""
    width, height, fps = 1920, 1080, 30
    try:
        meta = ffprobe_json(video)
        for s in meta.get("streams", []):
            if s.get("codec_type") == "video":
                width = int(s.get("width") or width)
                height = int(s.get("height") or height)
                num, _, den = str(s.get("r_frame_rate", "30/1")).partition("/")
                if den and float(den):
                    fps = max(1, round(float(num) / float(den)))
                break
    except Exception as exc:  # pragma: no cover - ffprobe edge cases
        warn(f"could not probe {video.name} ({exc}); assuming {width}x{height}@{fps}")
    duration = media_duration(video) or 1.0
    return width, height, fps, max(1, round(duration * fps))


def _public_dir(project_name: str) -> Path:
    d = CONFIG.remotion_dir / "public" / project_name
    d.mkdir(parents=True, exist_ok=True)
    return d


def _stage(src: Path, project_name: str) -> str:
    """Copy *src* into the Remotion public/ tree; return its staticFile path."""
    dst = _public_dir(project_name) / src.name
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        shutil.copy2(src, dst)
    # staticFile() resolves from remotion/public with forward slashes.
    return f"{project_name}/{src.name}"


def _find_music(pdir: Path) -> Path | None:
    assets = pdir / "assets"
    if not assets.is_dir():
        return None
    audio = [p for p in sorted(assets.rglob("*"))
             if p.is_file() and p.suffix.lower() in CONFIG.audio_exts]
    if not audio:
        return None
    # prefer a file under an assets/music folder or named like music
    for p in audio:
        if "music" in p.parent.name.lower() or "music" in p.stem.lower():
            return p
    return audio[0]


def _load_overlays(pdir: Path) -> list[dict]:
    """Optional timed lower-thirds from edits/overlays.json (editing-plan)."""
    f = pdir / "edits" / "overlays.json"
    if not f.is_file():
        return []
    try:
        data = read_json(f)
    except (OSError, ValueError):
        return []
    items = data.get("overlays", data) if isinstance(data, dict) else data
    out: list[dict] = []
    for o in items if isinstance(items, list) else []:
        entry = {
            "label": str(o.get("label", "")),
            "sub": str(o.get("sub", "")),
            "start": float(o.get("start", o.get("t", 0)) or 0),
            "duration": float(o.get("duration", 4.0) or 4.0),
        }
        icon = o.get("icon")
        if icon:
            entry["icon"] = str(icon)   # lucide name (banks/icons/icons.json)
        out.append(entry)
    return out


def _resolve_sfx(pdir: Path, token: str | None) -> Path | None:
    """Resolve an sfx token: a bank id (assets/sfx/<id>.wav or the sfx bank) or a path."""
    if not token:
        return None
    p = Path(token)
    if p.is_file():
        return p
    cand = pdir / "assets" / "sfx" / f"{token}.wav"
    if cand.is_file():
        return cand
    bank = CONFIG.banks / "sfx" / "audio" / f"{token}.wav"
    return bank if bank.is_file() else None


# ---------------------------------------------------------------------------
# build: stage a montage/ad segment timeline into the Remotion project
# ---------------------------------------------------------------------------
def build_segments_studio(project_name: str, pdir: Path, source_video: Path | None,
                          brand: dict | None, segments: list[dict],
                          music: Path | None = None,
                          music_volume: float = 0.28,
                          fps_override: int | None = None,
                          render_scale: float | None = None) -> Path:
    """Stage a montage/ad timeline (list of segment dicts) into Remotion.

    Each segment: {kind: clip|image|card, duration, label, sub, icon, motion,
    sfx, src, clipStart, placeholder, bg}. 'clip' windows index into
    *source_video*; 'image' uses assets/<src> (or renders as a placeholder when
    src is absent); 'card' is a branded text card. sfx is a bank id or a path.
    """
    step(f"Staging montage '{project_name}' ({len(segments)} segments)")
    if source_video is not None:
        width, height, fps, _ = _video_geometry(source_video)
        source_static: str | None = _stage(source_video, project_name)
    else:
        width, height, fps, source_static = 1920, 1080, 30, None

    staged: list[dict] = []
    total = 0.0
    for s in segments:
        seg = {k: v for k, v in s.items() if not k.startswith("_")}
        kind = seg.get("kind", "image")
        total += float(seg.get("duration", 3.0) or 3.0)
        if kind == "clip":
            seg["src"] = source_static
        elif kind == "image" and seg.get("src"):
            img = pdir / "assets" / str(seg["src"])
            seg["src"] = _stage(img, project_name) if img.is_file() else None
        else:
            seg["src"] = None
        sfx = _resolve_sfx(pdir, seg.get("sfx"))
        seg["sfx"] = _stage(sfx, project_name) if sfx else None
        staged.append(seg)

    if music is None:
        music = _find_music(pdir)
    music_src = _stage(music, project_name) if music else None
    out_fps = int(fps_override) if fps_override else fps
    frames = max(1, round(total * out_fps))

    props = {
        "project": project_name,
        "video": "",
        "width": width, "height": height, "fps": out_fps,
        "durationInFrames": frames,
        "brand": brand or {},
        "captions": [],
        "overlays": [],
        "segments": staged,
        "music": music_src,
        "musicVolume": music_volume,
        "captionNudge": 10,
        "overlayPosition": "bottom-center",
        "showBrandCards": False,
    }
    if render_scale:
        props["renderScale"] = float(render_scale)
    props_dir = CONFIG.remotion_dir / "props"
    props_dir.mkdir(parents=True, exist_ok=True)
    props_path = props_dir / f"{project_name}.json"
    write_json(props_path, props)
    info(f"staged {len(staged)} segments, total {total:.1f}s "
         f"({frames} frames @ {out_fps}fps)" + (", music" if music_src else ", no music"))
    info(f"preview live:  cd {CONFIG.rel(CONFIG.remotion_dir)} && npm start")
    return props_path


# ---------------------------------------------------------------------------
# build: stage inputs into the Remotion project
# ---------------------------------------------------------------------------
def build_studio(project_name: str, pdir: Path, video: Path,
                 captions_json: Path, brand: dict | None) -> Path:
    step(f"Staging '{project_name}' into the Remotion studio")
    width, height, fps, frames = _video_geometry(video)

    captions = read_json(captions_json) if captions_json.is_file() else []
    overlays = _load_overlays(pdir)

    music = _find_music(pdir)
    music_src = _stage(music, project_name) if music else None

    props = {
        "project": project_name,
        "video": _stage(video, project_name),
        "width": width,
        "height": height,
        "fps": fps,
        "durationInFrames": frames,
        "brand": brand or {},
        "captions": captions,
        "overlays": overlays,
        "music": music_src,
        # --- "Look" controls (edit live in Remotion Studio, Ctrl/Cmd+J).
        # Omitted caption fields fall back to the brand preset. ---
        "musicVolume": 0.12,
        "captionNudge": 10,
        "overlayPosition": "bottom-left",
        "showBrandCards": True,
    }

    props_dir = CONFIG.remotion_dir / "props"
    props_dir.mkdir(parents=True, exist_ok=True)
    props_path = props_dir / f"{project_name}.json"
    write_json(props_path, props)

    info(f"staged video + {len(captions)} caption tokens, {len(overlays)} overlays"
         + (", music" if music else ", no music"))
    info(f"preview live:  cd {CONFIG.rel(CONFIG.remotion_dir)} && npm start")
    info(f"then render:   uv run produce finalize {project_name}")
    return props_path


# ---------------------------------------------------------------------------
# render: drive Remotion to the finished video
# ---------------------------------------------------------------------------
def render_studio(project_name: str, pdir: Path) -> Path:
    props_path = CONFIG.remotion_dir / "props" / f"{project_name}.json"
    if not props_path.is_file():
        raise FileNotFoundError(
            f"No staged studio for '{project_name}'. Run 'produce edit {project_name}' first.")

    node_modules = CONFIG.remotion_dir / "node_modules"
    if not node_modules.is_dir():
        warn(f"remotion/node_modules missing -- run 'npm install' in "
             f"{CONFIG.rel(CONFIG.remotion_dir)} first.")

    props = read_json(props_path)
    base = props.get("project", project_name)
    # segment timelines have an empty `video`; fall back to the project name.
    video_name = Path(props.get("video") or "").stem or base
    out = pdir / "output" / f"{video_name}.FINAL.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)

    step(f"Rendering '{project_name}' with Remotion ({CONFIG.remotion.composition})")
    cmd = [
        _npx(), "remotion", "render", "src/index.ts", CONFIG.remotion.composition,
        str(out.resolve()),
        f"--props=props/{project_name}.json",
        f"--codec={CONFIG.remotion.codec}",
        f"--crf={CONFIG.remotion.crf}",
    ]
    scale = props.get("renderScale")
    if scale:
        cmd.append(f"--scale={scale}")
    run(cmd, cwd=str(CONFIG.remotion_dir))

    info(f"FINAL video: {CONFIG.rel(out)}")
    _write_launcher(pdir, out)
    return out


def _write_launcher(pdir: Path, final: Path) -> None:
    outdir = pdir / "output"
    play = outdir / "PLAY final video.cmd"
    play.write_text("@echo off\r\n" f'start "" "%~dp0{final.name}"\r\n',
                    encoding="utf-8")
    info(f"double-click to watch: {CONFIG.rel(play)}")

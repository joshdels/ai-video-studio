"""resolve_mcp.py -- a local MCP server for conversational editing in DaVinci.

Run as a stdio MCP server (registered in ``.mcp.json`` at the repo root), this
exposes the studio's Resolve adapter as tools an assistant can call. Open a
project's timeline, then *talk to it*: "trim the first clip to 5 seconds", "drop
the music track in", "import the captions", "render it out".

It is a thin layer over :mod:`videostudio.resolve`; all the Resolve-specific
logic lives there. Requires the ``mcp`` package (``uv sync --extra resolve``)
and a running DaVinci Resolve with Local scripting enabled.
"""
from __future__ import annotations

from pathlib import Path

try:
    from mcp.server.fastmcp import FastMCP
except ModuleNotFoundError as exc:  # pragma: no cover
    raise SystemExit(
        "The 'mcp' package is required for the Resolve MCP server. Install it "
        "with:  uv sync --extra resolve") from exc

from .common import require_project
from .config import CONFIG
from .resolve import ResolveError, Session, build_timeline

mcp = FastMCP("videostudio-resolve")


def _pdir(project: str) -> Path:
    return require_project(project)


@mcp.tool()
def list_projects() -> list[str]:
    """List studio projects available in the workspace."""
    ws = CONFIG.workspace
    if not ws.is_dir():
        return []
    return sorted(p.name for p in ws.iterdir()
                  if p.is_dir() and (p / "project.json").is_file())


@mcp.tool()
def build_studio_timeline(project: str, timeline_name: str = "") -> dict:
    """Build a Resolve timeline for a studio project from its pipeline output.

    Imports the tight master on V1, the segment SRT as an editable subtitle
    track, and any music/SFX in assets/. Resolve must be running.
    """
    pdir = _pdir(project)
    try:
        return build_timeline(project, pdir,
                              timeline_name=timeline_name or None)
    except ResolveError as exc:
        return {"error": str(exc)}


@mcp.tool()
def open_project(project: str) -> dict:
    """Open (or create) a project in the running Resolve and report its state."""
    try:
        sess = Session.open(project)
        tl = sess.project.GetCurrentTimeline()
        return {
            "project": sess.project.GetName(),
            "timeline": tl.GetName() if tl else None,
            "timeline_count": sess.project.GetTimelineCount(),
        }
    except ResolveError as exc:
        return {"error": str(exc)}


@mcp.tool()
def import_captions(project: str) -> dict:
    """Import the project's segment .srt into the current timeline as an
    editable subtitle track."""
    from .resolve import _pick_master, _pick_srt
    pdir = _pdir(project)
    master = _pick_master(pdir)
    srt = _pick_srt(pdir, master) if master else None
    if srt is None:
        return {"error": "No .srt found; transcribe the project first."}
    try:
        sess = Session.open(project)
        ok = sess.import_subtitles(srt)
        return {"imported": ok, "srt": CONFIG.rel(srt)}
    except ResolveError as exc:
        return {"error": str(exc)}


@mcp.tool()
def add_audio(project: str, kind: str = "music") -> dict:
    """Add the project's music or SFX (kind='music'|'sfx') onto an audio track
    of the current timeline."""
    from .resolve import _audio_assets
    pdir = _pdir(project)
    files = _audio_assets(pdir, kind)
    if not files:
        return {"error": f"No files in assets/{kind}/."}
    try:
        sess = Session.open(project)
        added = 0
        for f in files:
            items = sess.import_media([f])
            if items and sess.append_audio(items[0]):
                added += 1
        return {"added": added, "files": [CONFIG.rel(f) for f in files]}
    except ResolveError as exc:
        return {"error": str(exc)}


@mcp.tool()
def timeline_items(project: str) -> dict:
    """List the clips on video track 1 of the current timeline with their
    timeline in/out (seconds) -- useful before asking for a trim."""
    try:
        sess = Session.open(project)
        tl = sess.current_timeline()
        fps = float(sess.project.GetSetting("timelineFrameRate") or 30.0) or 30.0
        items = tl.GetItemListInTrack("video", 1) or []
        out = []
        for it in items:
            out.append({
                "name": it.GetName(),
                "start_s": round(it.GetStart() / fps, 2),
                "end_s": round(it.GetEnd() / fps, 2),
                "duration_s": round(it.GetDuration() / fps, 2),
            })
        return {"fps": fps, "clips": out}
    except ResolveError as exc:
        return {"error": str(exc)}


@mcp.tool()
def render(project: str, name: str = "", preset: str = "H.264 Master") -> dict:
    """Queue and start a render of the current timeline to the project's
    output/ folder using a render preset."""
    pdir = _pdir(project)
    out = pdir / "output"
    out.mkdir(parents=True, exist_ok=True)
    try:
        sess = Session.open(project)
        tl = sess.current_timeline()
        started = sess.render(out, name or tl.GetName(), preset=preset)
        return {"started": started, "output_dir": CONFIG.rel(out)}
    except ResolveError as exc:
        return {"error": str(exc)}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()

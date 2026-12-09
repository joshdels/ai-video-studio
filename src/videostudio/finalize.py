"""finalize.py -- composite everything into one double-clickable final video.

Takes the improved preview (ducked music + styled captions) and lays the
Remotion informational lower-thirds on top at their timed positions (from
``remotion/out/manifest.json``), then writes:

* ``output/<base>.FINAL.mp4`` -- the finished video (music + subtitles +
  animated text), ready to just watch;
* clickable ``.cmd`` launchers in ``output/`` so you can double-click to play
  the final video or jump to the DaVinci project.

If no Remotion overlays exist yet, it still produces the FINAL (music +
captions) and says so.
"""
from __future__ import annotations

import json
from pathlib import Path

from .common import ffmpeg_bin, info, run, step, warn
from .config import CONFIG

OVERLAY_SECONDS = 4.0   # each Remotion lower-third is 120f @ 30fps


def _manifest() -> list[dict]:
    mf = CONFIG.root / "remotion" / "out" / "manifest.json"
    if not mf.is_file():
        return []
    try:
        data = json.loads(mf.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def _base_video(pdir: Path) -> Path | None:
    prev = pdir / "previews"
    for cand in sorted(prev.glob("*.improved.mp4"),
                       key=lambda p: p.stat().st_mtime, reverse=True):
        return cand
    # fall back to the tight master
    edits = pdir / "edits"
    tights = sorted(edits.glob("*.tight.mp4"), key=lambda p: p.stat().st_mtime,
                    reverse=True)
    return tights[0] if tights else None


def finalize(project_name: str, pdir: Path) -> Path:
    base = _base_video(pdir)
    if base is None:
        raise FileNotFoundError(
            f"No base video for {project_name}; run 'produce edit' first.")
    overlays = _manifest()
    out = pdir / "output" / f"{base.stem.replace('.improved', '')}.FINAL.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)

    step(f"Finalizing '{project_name}' ({len(overlays)} animated overlays)")

    cmd = [ffmpeg_bin(), "-y", "-i", str(base.resolve())]
    ov_paths = []
    for o in overlays:
        p = CONFIG.root / o["file"]
        if p.is_file():
            ov_paths.append((p, float(o.get("start", 0))))
            cmd += ["-i", str(p.resolve())]

    if ov_paths:
        parts = []
        prev = "0:v"
        for i, (p, start) in enumerate(ov_paths):
            idx = i + 1
            parts.append(f"[{idx}:v]setpts=PTS-STARTPTS+{start}/TB[o{i}]")
            lbl = f"t{i}"
            parts.append(
                f"[{prev}][o{i}]overlay=format=auto:eof_action=pass:"
                f"enable='between(t,{start},{start + OVERLAY_SECONDS})'[{lbl}]")
            prev = lbl
        filtergraph = ";".join(parts)
        cmd += ["-filter_complex", filtergraph, "-map", f"[{prev}]",
                "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "20", "-c:a", "copy", "-movflags", "+faststart",
                str(out.resolve())]
    else:
        warn("No Remotion overlays found -- finalizing with music + captions only.")
        cmd += ["-c", "copy", "-movflags", "+faststart", str(out.resolve())]

    run(cmd)
    info(f"FINAL video: {CONFIG.rel(out)}")
    _write_launchers(pdir, out)
    return out


def _write_launchers(pdir: Path, final: Path) -> None:
    """Double-clickable helpers in output/."""
    outdir = pdir / "output"
    fcpxml = next(iter(sorted(outdir.glob("*.fcpxml"))), None)

    play = outdir / "PLAY final video.cmd"
    play.write_text(
        "@echo off\r\n"
        f'start "" "%~dp0{final.name}"\r\n',
        encoding="utf-8")

    if fcpxml:
        dav = outdir / "Open in DaVinci.cmd"
        dav.write_text(
            "@echo off\r\n"
            "echo Opening DaVinci Resolve and this project's folder.\r\n"
            "echo In Resolve: File ^> Import ^> Timeline, then pick:\r\n"
            f"echo    {fcpxml.name}\r\n"
            'start "" "C:\\Program Files\\Blackmagic Design\\DaVinci Resolve\\Resolve.exe"\r\n'
            'start "" "%~dp0"\r\n',
            encoding="utf-8")
    info(f"double-click to watch: {CONFIG.rel(play)}")
    if fcpxml:
        info(f"double-click for DaVinci: {CONFIG.rel(outdir / 'Open in DaVinci.cmd')}")

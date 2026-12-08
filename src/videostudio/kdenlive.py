"""Assemble a Kdenlive-openable project (MLT XML) from the pipeline output.

Per AGENTS.md we don't build a custom editor -- Kdenlive is the edit surface.
This hands the human editor a timeline that already contains the tight,
captioned cut, plus a background-music track when one is provided, so they open
straight into the last edit.

**How the project is built.** Hand-written Kdenlive XML is version-sensitive and
easy to get subtly wrong (a malformed document makes Kdenlive hang on
"Validating project"). So when MLT's ``melt`` tool is available -- it ships with
Kdenlive -- we let *it* generate the project. melt serializes its own object
model, so the result is valid MLT by construction and Kdenlive imports it
cleanly. A minimal, correct fallback is written only if melt can't be found.

* V1  the tightened (silence-trimmed), captioned clip.
* A track with a **music bed** if a file is in ``<project>/assets/music`` (mixed
  with the clip audio via an MLT ``mix`` transition; balance it in Kdenlive).
* The segment-level ``.srt`` is written alongside for one-click subtitle import.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path

from .common import ffprobe_json, info, run, step, warn
from .config import CONFIG

# melt ships with Kdenlive; look on PATH first, then common install locations.
_MELT_CANDIDATES = (
    r"C:\Program Files\kdenlive\bin\melt.exe",
    r"C:\Program Files (x86)\kdenlive\bin\melt.exe",
    "/usr/bin/melt",
    "/usr/local/bin/melt",
    "/opt/homebrew/bin/melt",
)


def _find_melt() -> str | None:
    exe = shutil.which("melt") or shutil.which("melt.exe")
    if exe:
        return exe
    return next((c for c in _MELT_CANDIDATES if Path(c).is_file()), None)


def _video_profile(video: Path) -> dict:
    meta = ffprobe_json(video)
    v = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), {})
    w, h = int(v.get("width", 1920)), int(v.get("height", 1080))
    fr = v.get("avg_frame_rate", "30/1")
    try:
        num, den = (int(x) for x in fr.split("/"))
        fps = (num / den) if den else 30.0
    except (ValueError, ZeroDivisionError):
        fps = 30.0
    dur = float(meta.get("format", {}).get("duration", 0) or 0)
    return {"w": w, "h": h, "fps": round(fps, 3), "duration": dur}


def _audio_assets(project_dir: Path, subfolder: str) -> list[Path]:
    d = project_dir / "assets" / subfolder
    if not d.is_dir():
        return []
    exts = CONFIG.audio_exts
    return sorted(p for p in d.iterdir()
                  if p.is_file() and p.suffix.lower() in exts)


def _music_file(project_dir: Path) -> Path | None:
    """First track found in assets/music -- used as a continuous bed."""
    music = _audio_assets(project_dir, "music")
    return music[0] if music else None


def _out_frames(video: Path) -> int:
    prof = _video_profile(video)
    return max(1, int(round(prof["duration"] * prof["fps"])) - 1)


# ---------------------------------------------------------------------------
# Fallback: a minimal, valid single-video-track MLT (used only without melt).
# ---------------------------------------------------------------------------
def _fallback_mlt(video: Path) -> str:
    prof = _video_profile(video)
    out = _out_frames(video)
    res = str(video.resolve())
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f'<mlt LC_NUMERIC="C" version="7.0.0" root="{CONFIG.root}">\n'
        f'  <profile description="studio" width="{prof["w"]}" height="{prof["h"]}" '
        'progressive="1" sample_aspect_num="1" sample_aspect_den="1" '
        f'display_aspect_num="{prof["w"]}" display_aspect_den="{prof["h"]}" '
        f'frame_rate_num="{int(round(prof["fps"]))}" frame_rate_den="1" colorspace="709"/>\n'
        f'  <producer id="producer0" in="0" out="{out}">\n'
        f'    <property name="length">{out + 1}</property>\n'
        '    <property name="eof">pause</property>\n'
        f'    <property name="resource">{res}</property>\n'
        '    <property name="mlt_service">avformat</property>\n'
        '  </producer>\n'
        '  <playlist id="playlist0">\n'
        f'    <entry producer="producer0" in="0" out="{out}"/>\n'
        '  </playlist>\n'
        f'  <tractor id="tractor0" in="0" out="{out}">\n'
        '    <track producer="playlist0"/>\n'
        '  </tractor>\n'
        '</mlt>\n'
    )


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------
def export_kdenlive(video: Path, out: Path, project_dir: Path, *,
                    captions_json: Path | None = None,
                    srt: Path | None = None, words_per: int | None = None) -> Path:
    step(f"Building Kdenlive project for {video.name}")
    out.parent.mkdir(parents=True, exist_ok=True)
    music = _music_file(project_dir)
    melt = _find_melt()

    if melt:
        cmd = [melt, str(video.resolve())]
        if music:
            cmd += ["-track", str(music.resolve()), f"out={_out_frames(video)}",
                    "-transition", "mix:-1", "a_track=0", "b_track=1"]
        cmd += ["-consumer", f"xml:{out}"]
        run(cmd, capture_output=True, text=True)
        # re-parse with melt as a validity check (no output, just exit code)
        check = subprocess.run([melt, str(out), "-consumer", "null", "-silent"],
                               capture_output=True, text=True)
        if check.returncode != 0:
            warn("melt could not re-parse the generated project; it may not open.")
    else:
        warn("melt (ships with Kdenlive) not found on PATH -- writing a basic "
             "video-only project; install Kdenlive for a fuller one.")
        out.write_text(_fallback_mlt(video), encoding="utf-8")
        if music:
            warn(f"music '{music.name}' not added (needs melt); add it in Kdenlive.")

    info(f"Kdenlive project: {out}")
    if srt and srt.is_file():
        info(f"Load subtitles in Kdenlive from: {srt}")
    if music:
        info(f"Music bed: {music.name} (mixed with clip audio; balance in Kdenlive)")
    else:
        info("Tip: drop a track in assets/music/ and re-run to add a music bed.")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Export a Kdenlive-openable project.")
    ap.add_argument("video", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--project-dir", type=Path, default=Path.cwd(),
                    help="project workspace dir (for assets/music)")
    ap.add_argument("--srt", type=Path, default=None)
    args = ap.parse_args()
    export_kdenlive(args.video, args.out, args.project_dir, srt=args.srt)


if __name__ == "__main__":
    main()

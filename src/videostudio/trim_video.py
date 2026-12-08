"""Trim a video to a time range. Source media is never modified.

Re-encodes (libx264/aac) so the cut is frame-accurate and caption timing on
the trimmed clip stays in sync.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .common import ffmpeg_bin, info, run, step


def trim(src: Path, dst: Path, start: float = 0.0, duration: float = 120.0) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    step(f"Trimming {src.name}: start={start}s duration={duration}s -> {dst.name}")
    run([
        ffmpeg_bin(), "-y",
        "-ss", str(start),
        "-i", str(src),
        "-t", str(duration),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart",
        str(dst),
    ])
    info(f"trimmed clip: {dst}")
    return dst


def main() -> None:
    ap = argparse.ArgumentParser(description="Trim a video to a time range.")
    ap.add_argument("src", type=Path)
    ap.add_argument("dst", type=Path)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--duration", type=float, default=120.0)
    args = ap.parse_args()
    trim(args.src, args.dst, args.start, args.duration)


if __name__ == "__main__":
    main()

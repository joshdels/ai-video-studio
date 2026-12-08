"""Extract a clean mono WAV from a source video/audio file.

16 kHz mono is what Whisper-family models expect, so extracting once here
avoids re-decoding the video on every transcription run. The sample rate is a
config default (``[tool.videostudio].defaults.sample_rate``), overridable per
call. The source file is never modified.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .common import ffmpeg_bin, info, run, step
from .config import CONFIG


def extract_audio(src: Path, dst: Path, sample_rate: int | None = None) -> Path:
    sample_rate = sample_rate or CONFIG.defaults.sample_rate
    dst.parent.mkdir(parents=True, exist_ok=True)
    step(f"Extracting audio: {src.name} -> {dst.name}")
    run([
        ffmpeg_bin(), "-y",
        "-i", str(src),
        "-vn",                      # drop video
        "-ac", "1",                 # mono
        "-ar", str(sample_rate),    # resample
        "-c:a", "pcm_s16le",        # 16-bit PCM WAV
        str(dst),
    ])
    info(f"audio ready: {dst}")
    return dst


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract mono WAV from media.")
    ap.add_argument("src", type=Path, help="source video/audio file")
    ap.add_argument("dst", type=Path, help="output .wav path")
    ap.add_argument("--rate", type=int, default=CONFIG.defaults.sample_rate)
    args = ap.parse_args()
    extract_audio(args.src, args.dst, args.rate)


if __name__ == "__main__":
    main()

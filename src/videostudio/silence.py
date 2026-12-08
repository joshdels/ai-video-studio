"""Trim dead silence out of a clip so it holds attention from the first second.

A talking-head recording is full of dead air: breaths, pauses, "umm" gaps, the
beat before someone starts. Those kill retention. This module detects silence
with FFmpeg's ``silencedetect`` filter, works out the *speech* segments
(the complement), keeps a little padding so words are never clipped, then
re-assembles only the speech into a new, tighter clip. The source is immutable.

All thresholds come from ``[tool.videostudio].defaults`` (``silence_db``,
``silence_min``, ``keep_pad``) and are overridable per call / via env vars.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from .common import ffmpeg_bin, info, media_duration, run, step, warn
from .config import CONFIG

_START_RE = re.compile(r"silence_start:\s*([0-9.]+)")
_END_RE = re.compile(r"silence_end:\s*([0-9.]+)")


def detect_silences(src: Path, noise_db: float, min_dur: float) -> list[tuple[float, float]]:
    """Return [(start, end), ...] silence intervals via ffmpeg silencedetect."""
    exe = ffmpeg_bin()
    proc = run(
        [exe, "-i", str(src), "-af",
         f"silencedetect=noise={noise_db}dB:d={min_dur}",
         "-f", "null", "-"],
        capture_output=True, text=True,
    )
    log = proc.stderr or ""
    silences: list[tuple[float, float]] = []
    pending: float | None = None
    for line in log.splitlines():
        if (m := _START_RE.search(line)):
            pending = float(m.group(1))
        elif (m := _END_RE.search(line)) and pending is not None:
            silences.append((pending, float(m.group(1))))
            pending = None
    return silences


def speech_segments(duration: float, silences: list[tuple[float, float]],
                    pad: float) -> list[tuple[float, float]]:
    """Invert silence into kept speech ranges, padded and merged."""
    keep: list[tuple[float, float]] = []
    cursor = 0.0
    for s_start, s_end in silences:
        seg_end = min(s_start + pad, duration)
        if seg_end > cursor:
            keep.append((cursor, seg_end))
        cursor = max(cursor, s_end - pad)
    if cursor < duration:
        keep.append((cursor, duration))

    # merge overlaps/touching ranges produced by padding
    merged: list[tuple[float, float]] = []
    for a, b in keep:
        if a >= b:
            continue
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    return merged


def _build_filter(segments: list[tuple[float, float]], has_audio: bool) -> str:
    parts, vlabels, alabels = [], [], []
    for i, (a, b) in enumerate(segments):
        parts.append(
            f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[v{i}]")
        vlabels.append(f"[v{i}]")
        if has_audio:
            parts.append(
                f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS[a{i}]")
            alabels.append(f"[a{i}]")
    n = len(segments)
    if has_audio:
        parts.append("".join(f"{v}{a}" for v, a in zip(vlabels, alabels))
                     + f"concat=n={n}:v=1:a=1[vout][aout]")
    else:
        parts.append("".join(vlabels) + f"concat=n={n}:v=1:a=0[vout]")
    return ";".join(parts)


def trim_silence(src: Path, dst: Path, *, noise_db: float | None = None,
                 min_dur: float | None = None, pad: float | None = None,
                 has_audio: bool = True) -> Path:
    d = CONFIG.defaults
    noise_db = d.silence_db if noise_db is None else noise_db
    min_dur = d.silence_min if min_dur is None else min_dur
    pad = d.keep_pad if pad is None else pad

    step(f"Trimming dead silence from {src.name} "
         f"(< {noise_db}dB for > {min_dur}s)")
    duration = media_duration(src)
    if duration <= 0:
        warn("could not read duration; copying through without silence trim")
        duration = 0.0

    silences = detect_silences(src, noise_db, min_dur)
    segments = speech_segments(duration, silences, pad) if duration else []

    if not silences or not segments:
        info("no trimmable silence found -- re-encoding straight through")
        segments = [(0.0, duration)] if duration else []

    kept = sum(b - a for a, b in segments)
    cut = max(0.0, duration - kept)
    info(f"{len(silences)} silence gaps -> {len(segments)} speech segments; "
         f"removed ~{cut:.1f}s ({(cut / duration * 100) if duration else 0:.0f}%)")

    dst.parent.mkdir(parents=True, exist_ok=True)
    filtergraph = _build_filter(segments, has_audio)
    cmd = [ffmpeg_bin(), "-y", "-i", str(src),
           "-filter_complex", filtergraph, "-map", "[vout]"]
    if has_audio:
        cmd += ["-map", "[aout]", "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-movflags", "+faststart", str(dst)]
    run(cmd)
    info(f"tightened clip: {dst}")
    return dst


def main() -> None:
    d = CONFIG.defaults
    ap = argparse.ArgumentParser(description="Trim dead silence out of a clip.")
    ap.add_argument("src", type=Path)
    ap.add_argument("dst", type=Path)
    ap.add_argument("--db", type=float, default=d.silence_db,
                    help="silence threshold in dB (default from config)")
    ap.add_argument("--min", type=float, default=d.silence_min,
                    help="minimum silence length to cut, seconds")
    ap.add_argument("--pad", type=float, default=d.keep_pad,
                    help="padding kept around speech, seconds")
    ap.add_argument("--no-audio", action="store_true", help="source has no audio track")
    args = ap.parse_args()
    trim_silence(args.src, args.dst, noise_db=args.db, min_dur=args.min,
                 pad=args.pad, has_audio=not args.no_audio)


if __name__ == "__main__":
    main()

"""Turn a normalized transcript JSON into SRT subtitles and word-level captions.

Inputs : transcripts/<name>.json  (shape produced by transcribe.py)
Outputs: transcripts/<name>.srt            segment-level SRT
         transcripts/<name>.captions.json  flat word list for Remotion

The captions.json shape matches @remotion/captions:
    [{"text": "word ", "startMs": 0, "endMs": 400, "timestampMs": 200,
      "confidence": 0.9}]
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .common import info, read_json, step, write_json


def _fmt_ts(seconds: float) -> str:
    """Seconds -> SRT timestamp HH:MM:SS,mmm."""
    if seconds < 0:
        seconds = 0.0
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(transcript: dict) -> str:
    lines: list[str] = []
    for i, seg in enumerate(transcript["segments"], start=1):
        lines.append(str(i))
        lines.append(f"{_fmt_ts(seg['start'])} --> {_fmt_ts(seg['end'])}")
        lines.append(seg["text"])
        lines.append("")
    return "\n".join(lines)


def to_captions(transcript: dict) -> list[dict]:
    caps: list[dict] = []
    for seg in transcript["segments"]:
        words = seg.get("words") or []
        if not words:
            caps.append({
                "text": seg["text"],
                "startMs": int(seg["start"] * 1000),
                "endMs": int(seg["end"] * 1000),
                "timestampMs": int((seg["start"] + seg["end"]) * 500),
                "confidence": None,
            })
            continue
        for w in words:
            caps.append({
                "text": w["word"],
                "startMs": int(w["start"] * 1000),
                "endMs": int(w["end"] * 1000),
                "timestampMs": int((w["start"] + w["end"]) * 500),
                "confidence": w.get("prob"),
            })
    return caps


def generate(transcript_json: Path) -> tuple[Path, Path]:
    step(f"Generating subtitles from {transcript_json.name}")
    data = read_json(transcript_json)

    srt_path = transcript_json.with_suffix(".srt")
    srt_path.write_text(to_srt(data), encoding="utf-8")
    info(f"wrote {srt_path}")

    caps_path = transcript_json.with_suffix(".captions.json")
    write_json(caps_path, to_captions(data))
    return srt_path, caps_path


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate SRT + word captions from transcript JSON.")
    ap.add_argument("transcript_json", type=Path)
    args = ap.parse_args()
    generate(args.transcript_json)


if __name__ == "__main__":
    main()

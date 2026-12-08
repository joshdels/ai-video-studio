"""Tests for subtitle/caption conversion (pure stdlib, no ML deps needed).

Run:  uv run pytest   (or: python -m pytest)
"""
import sys
from pathlib import Path

# allow running the file directly; pytest uses [tool.pytest.ini_options].pythonpath
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from videostudio.generate_subtitles import _fmt_ts, to_captions, to_srt  # noqa: E402

SAMPLE = {
    "language": "en",
    "segments": [
        {"id": 0, "start": 0.0, "end": 1.5, "text": "Hello world",
         "words": [
             {"start": 0.0, "end": 0.6, "word": "Hello", "prob": 0.99},
             {"start": 0.6, "end": 1.5, "word": " world", "prob": 0.97},
         ]},
        {"id": 1, "start": 1.5, "end": 3.0, "text": "No words here", "words": []},
    ],
}


def test_fmt_ts():
    assert _fmt_ts(0) == "00:00:00,000"
    assert _fmt_ts(3661.25) == "01:01:01,250"


def test_to_srt():
    srt = to_srt(SAMPLE)
    assert "1\n00:00:00,000 --> 00:00:01,500\nHello world" in srt
    assert "2\n00:00:01,500 --> 00:00:03,000\nNo words here" in srt


def test_to_captions_word_level_and_fallback():
    caps = to_captions(SAMPLE)
    # two words from seg 0 + one fallback for seg 1
    assert len(caps) == 3
    assert caps[0] == {"text": "Hello", "startMs": 0, "endMs": 600,
                       "timestampMs": 300, "confidence": 0.99}
    assert caps[2]["text"] == "No words here"  # fallback whole-segment caption


if __name__ == "__main__":
    test_fmt_ts()
    test_to_srt()
    test_to_captions_word_level_and_fallback()
    print("ok: all subtitle tests passed")

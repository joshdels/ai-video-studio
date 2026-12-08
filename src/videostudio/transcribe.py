"""Multilingual transcription engine (pluggable).

The pipeline talks to transcription through the small `TranscriptionEngine`
interface below, so a Philippine-language fine-tuned model can be dropped in
later by adding a new engine class -- without touching the rest of the code.

Defaults (engine/model/device/language) come from
``[tool.videostudio].defaults`` so they are never hard-coded here.

Current engine: Faster Whisper (CTranslate2). CPU by default; GPU optional.

Note on languages: standard Whisper does NOT reliably handle Cebuano/Bisaya.
Treat Bisaya output as best-effort and always review it. Tagalog and English
are well supported. Never auto-translate -- the speaker's language is preserved.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Protocol

from .common import fail, info, step, warn, write_json
from .config import CONFIG


# ---------------------------------------------------------------------------
# Engine interface
# ---------------------------------------------------------------------------
class TranscriptionEngine(Protocol):
    name: str

    def transcribe(self, audio: Path, language: str | None) -> dict:
        ...


class FasterWhisperEngine:
    """Wraps faster_whisper.WhisperModel and normalizes its output."""

    def __init__(self, model_size: str = "small", device: str = "cpu",
                 compute_type: str | None = None):
        try:
            from faster_whisper import WhisperModel  # noqa: F401
        except ImportError:
            fail(
                "faster-whisper is not installed in this environment.\n"
                "Install the project with:  uv sync\n"
                "See docs/SETUP.md (and the Python 3.12 note) if install fails."
            )
        from faster_whisper import WhisperModel

        if compute_type is None:
            compute_type = "int8" if device == "cpu" else "float16"
        self.name = f"faster-whisper:{model_size}"
        self.model_size = model_size
        info(f"loading model '{model_size}' on {device} ({compute_type}) ...")
        self._model = WhisperModel(model_size, device=device,
                                   compute_type=compute_type)

    def transcribe(self, audio: Path, language: str | None) -> dict:
        segments, inf = self._model.transcribe(
            str(audio),
            language=language,          # None -> auto-detect
            word_timestamps=True,
            vad_filter=True,            # skip long silences
        )
        out_segments = []
        full_text: list[str] = []
        for seg in segments:
            words = [
                {"start": round(w.start, 3), "end": round(w.end, 3),
                 "word": w.word, "prob": round(w.probability, 3)}
                for w in (seg.words or [])
            ]
            out_segments.append({
                "id": seg.id,
                "start": round(seg.start, 3),
                "end": round(seg.end, 3),
                "text": seg.text.strip(),
                "words": words,
            })
            full_text.append(seg.text.strip())
            info(f"  [{seg.end:7.1f}s] {seg.text.strip()[:70]}")

        return {
            "language": inf.language,
            "language_probability": round(inf.language_probability, 3),
            "model": self.name,
            "duration": round(inf.duration, 3),
            "text": " ".join(full_text).strip(),
            "segments": out_segments,
        }


# Engine registry -- add a new class here to make it swappable from the CLI.
ENGINES = {"faster-whisper": FasterWhisperEngine}


def get_engine(engine: str, model_size: str, device: str) -> TranscriptionEngine:
    if engine not in ENGINES:
        fail(f"Unknown engine '{engine}'. Available: {', '.join(ENGINES)}")
    return ENGINES[engine](model_size=model_size, device=device)


def transcribe_file(audio: Path, out_json: Path, *, engine: str | None = None,
                    model_size: str | None = None, device: str | None = None,
                    language: str | None = None) -> dict:
    d = CONFIG.defaults
    engine = engine or d.engine
    model_size = model_size or d.model
    device = device or d.device

    step(f"Transcribing {audio.name}")
    eng = get_engine(engine, model_size, device)
    result = eng.transcribe(audio, language)
    write_json(out_json, result)

    lang = result["language"]
    prob = result["language_probability"]
    info(f"detected language: {lang} (p={prob})")
    if lang in {"ceb"} or (language == "ceb"):
        warn("Cebuano/Bisaya recognition is best-effort -- review carefully.")
    # also drop a plain-text transcript next to the JSON
    txt = out_json.with_suffix(".txt")
    txt.write_text(result["text"] + "\n", encoding="utf-8")
    info(f"wrote {CONFIG.rel(txt)}")
    return result


def main() -> None:
    d = CONFIG.defaults
    ap = argparse.ArgumentParser(description="Transcribe audio to normalized JSON.")
    ap.add_argument("audio", type=Path, help="wav (or any media ffmpeg reads)")
    ap.add_argument("out_json", type=Path, help="output transcript .json path")
    ap.add_argument("--engine", default=d.engine)
    ap.add_argument("--model", default=d.model,
                    help="tiny|base|small|medium|large-v3 (bigger = slower, better)")
    ap.add_argument("--device", default=d.device, choices=["cpu", "cuda"])
    ap.add_argument("--language", default=d.language or None,
                    help="force a language code (en, tl, ceb). Omit to auto-detect.")
    args = ap.parse_args()
    transcribe_file(args.audio, args.out_json, engine=args.engine,
                    model_size=args.model, device=args.device,
                    language=args.language)


if __name__ == "__main__":
    main()

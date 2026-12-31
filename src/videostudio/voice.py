"""Voiceover / narration engine (pluggable, local-first).

Narration method is chosen **per video** and talked to through the small
``VoiceEngine`` interface below — the same pattern as ``transcribe.py`` — so a
cloud TTS or a voice-clone provider can be dropped in later without touching the
rest of the pipeline.

Methods
-------
- ``script``  (default, **local**): writes a timed narration script to
  ``edits/voiceover.md`` for the user to record in their own voice. No network,
  no key, no audio synthesis.
- ``tts`` / ``clone`` (**gated, off by default**): synthesize audio via an
  external provider. Disabled until a provider + key are configured AND the user
  gives per-use permission — local-first and privacy come first (see AGENTS.md).

Standard-library only, so this imports before any optional cloud SDK exists.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from .common import fail, info, write_json  # noqa: F401  (write_json kept for engines)
from .config import CONFIG


@dataclass(frozen=True)
class VoiceResult:
    """Outcome of a voiceover request."""
    method: str
    script_path: Path | None
    audio_path: Path | None          # None for the local 'script' method
    note: str = ""


# ---------------------------------------------------------------------------
# Engine interface
# ---------------------------------------------------------------------------
class VoiceEngine(Protocol):
    name: str
    produces_audio: bool

    def generate(self, lines: list[str], out_dir: Path,
                 *, voice: str | None = None) -> VoiceResult:
        ...


class ScriptVoiceEngine:
    """Local default: write a narration script the user records themselves.

    ``lines`` are the spoken lines **in the speaker's own language** (never
    translated). They are written to ``<out_dir>/voiceover.md`` as a simple,
    recordable script. No audio is produced and nothing leaves the machine.
    """

    name = "script"
    produces_audio = False

    def generate(self, lines: list[str], out_dir: Path,
                 *, voice: str | None = None) -> VoiceResult:
        out_dir.mkdir(parents=True, exist_ok=True)
        script_path = out_dir / "voiceover.md"
        body = ["# Voiceover script", "",
                "_Record these lines in your own voice. Preserve the original "
                "language — do not translate._", ""]
        for i, line in enumerate(lines, 1):
            body.append(f"{i}. {line}")
        script_path.write_text("\n".join(body) + "\n", encoding="utf-8")
        info(f"wrote {CONFIG.rel(script_path)} (record this yourself)")
        return VoiceResult(method=self.name, script_path=script_path,
                           audio_path=None,
                           note="Local script — record it in your own voice.")


class CloudVoiceEngine:
    """Gated stub for cloud TTS / voice-clone. Intentionally not wired.

    Turning this on is a later increment: add the provider SDK as an optional
    dependency, read the key from the environment, and require explicit per-use
    permission before any script text is sent off the machine.
    """

    name = "cloud"
    produces_audio = True

    def generate(self, lines: list[str], out_dir: Path,
                 *, voice: str | None = None) -> VoiceResult:
        fail(
            "Cloud voiceover (TTS / voice clone) is not enabled.\n"
            "It stays off by default (local-first + privacy). To enable it: add a "
            "provider, set its key in the environment, and confirm per use.\n"
            "For now use the local 'script' method and record the voiceover "
            "yourself."
        )
        raise AssertionError("unreachable")  # fail() raises SystemExit


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------
def build_voice_engine(method: str = "script") -> VoiceEngine:
    """Return a voice engine for *method* ('script' local default, else gated)."""
    if method in ("", "script", "self", "record"):
        return ScriptVoiceEngine()
    if method in ("tts", "clone", "cloud", "ai"):
        return CloudVoiceEngine()
    fail(f"Unknown voiceover method '{method}'. Use 'script' (local) or a gated "
         "cloud method ('tts'/'clone').")
    raise AssertionError("unreachable")


__all__ = ["VoiceEngine", "VoiceResult", "ScriptVoiceEngine",
           "CloudVoiceEngine", "build_voice_engine"]

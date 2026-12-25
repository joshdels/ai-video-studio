"""soundgen.py -- synthesize royalty-free music beds and common SFX.

We never ship or commit licensed audio (see AGENTS.md / .gitignore). So instead
of bundling copyrighted sound, this generates original, royalty-free assets from
scratch with the standard library only (``wave`` + ``math`` + ``random``): a
calm corporate music bed and the handful of SFX a product walkthrough actually
uses (whoosh, click, pop, swoosh, ding, transition hit).

They land in a project's ``assets/music`` and ``assets/sfx`` folders; Remotion
picks up the music bed as a low background track at render time (see
``studio.py`` / ``produce finalize``). Levels are kept low so a bed sits under a
voiceover.

Run:  uv run gen-sounds <project>            # into that project's assets/
      uv run gen-sounds <project> --force    # overwrite existing
"""
from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

from .common import fail, info, require_project, step
from .config import CONFIG

SR = 44100            # sample rate
AMP = 32767           # 16-bit full scale


# ---------------------------------------------------------------------------
# tiny DSP helpers (mono float lists in [-1, 1])
# ---------------------------------------------------------------------------
def _sine(freq: float, dur: float, vol: float = 1.0) -> list[float]:
    n = int(SR * dur)
    return [vol * math.sin(2 * math.pi * freq * i / SR) for i in range(n)]


def _noise(dur: float, vol: float = 1.0) -> list[float]:
    n = int(SR * dur)
    return [vol * (random.random() * 2 - 1) for i in range(n)]


def _mix(*tracks: list[float]) -> list[float]:
    n = max((len(t) for t in tracks), default=0)
    out = [0.0] * n
    for t in tracks:
        for i, v in enumerate(t):
            out[i] += v
    return out


def _env(sig: list[float], attack: float, release: float) -> list[float]:
    """Linear fade in/out (seconds)."""
    n = len(sig)
    a = max(1, int(SR * attack))
    r = max(1, int(SR * release))
    out = list(sig)
    for i in range(min(a, n)):
        out[i] *= i / a
    for i in range(min(r, n)):
        out[n - 1 - i] *= i / r
    return out


def _onepole_lowpass(sig: list[float], alpha: float) -> list[float]:
    """Cheap smoothing filter; lower alpha = darker."""
    out = [0.0] * len(sig)
    prev = 0.0
    for i, v in enumerate(sig):
        prev = prev + alpha * (v - prev)
        out[i] = prev
    return out


def _normalize(sig: list[float], peak: float) -> list[float]:
    m = max((abs(v) for v in sig), default=0.0)
    if m == 0:
        return sig
    g = peak / m
    return [v * g for v in sig]


def _write_wav(path: Path, sig: list[float], *, stereo: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frames = bytearray()
    for v in sig:
        s = max(-1.0, min(1.0, v))
        frames += struct.pack("<h", int(s * AMP))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2 if stereo else 1)
        w.setsampwidth(2)
        w.setframerate(SR)
        if stereo:
            # duplicate mono into both channels
            doubled = bytearray()
            for i in range(0, len(frames), 2):
                doubled += frames[i:i + 2] * 2
            w.writeframes(bytes(doubled))
        else:
            w.writeframes(bytes(frames))


# ---------------------------------------------------------------------------
# music bed -- calm, modern corporate pad (low, loops under a VO)
# ---------------------------------------------------------------------------
def music_bed(dur: float = 32.0) -> list[float]:
    # C major 9 pad: C3 E3 G3 B3 D4 -- soft, non-distracting
    freqs = [130.81, 164.81, 196.00, 246.94, 293.66]
    layers = []
    for k, f in enumerate(freqs):
        sig = _sine(f, dur, vol=0.5)
        # slow amplitude shimmer, each voice at its own rate
        lfo_rate = 0.07 + 0.03 * k
        sig = [v * (0.75 + 0.25 * math.sin(2 * math.pi * lfo_rate * i / SR))
               for i, v in enumerate(sig)]
        layers.append(sig)
    pad = _onepole_lowpass(_mix(*layers), 0.02)   # dark, mellow
    pad = _env(pad, attack=2.0, release=3.0)
    return _normalize(pad, 0.5)                    # headroom to sit under VO


# ---------------------------------------------------------------------------
# SFX -- the common walkthrough set
# ---------------------------------------------------------------------------
def sfx_whoosh() -> list[float]:
    sig = _noise(0.6, 1.0)
    n = len(sig)
    # band-ish: lowpass then shape with a rise-then-fall envelope
    sig = _onepole_lowpass(sig, 0.08)
    shaped = [v * math.sin(math.pi * i / n) for i, v in enumerate(sig)]
    return _normalize(_env(shaped, 0.02, 0.1), 0.7)


def sfx_click() -> list[float]:
    sig = _mix(_sine(2200, 0.03, 0.8), _noise(0.03, 0.3))
    return _normalize(_env(sig, 0.001, 0.02), 0.6)


def sfx_pop() -> list[float]:
    # quick pitch-dropping blip
    n = int(SR * 0.12)
    out = []
    for i in range(n):
        f = 900 - 500 * (i / n)
        out.append(math.sin(2 * math.pi * f * i / SR))
    return _normalize(_env(out, 0.002, 0.08), 0.6)


def sfx_swoosh_up() -> list[float]:
    sig = _noise(0.5, 1.0)
    n = len(sig)
    # rising brightness: increase lowpass alpha over time by blending
    dark = _onepole_lowpass(sig, 0.03)
    bright = _onepole_lowpass(sig, 0.25)
    out = [dark[i] * (1 - i / n) + bright[i] * (i / n) for i in range(n)]
    shaped = [v * (i / n) for i, v in enumerate(out)]   # swell up
    return _normalize(_env(shaped, 0.01, 0.06), 0.7)


def sfx_ding() -> list[float]:
    # two-note confirmation (A5 -> E6)
    a = _env(_sine(880, 0.25, 0.8), 0.005, 0.2)
    b = _env(_sine(1318.5, 0.6, 0.7), 0.005, 0.5)
    tail = [0.0] * len(a) + b
    head = a + [0.0] * len(b)
    return _normalize(_mix(head, tail), 0.6)


def sfx_transition() -> list[float]:
    thump = _env(_sine(70, 0.4, 1.0), 0.005, 0.35)
    air = _onepole_lowpass(_noise(0.4, 0.5), 0.1)
    air = [v * math.sin(math.pi * i / len(air)) for i, v in enumerate(air)]
    return _normalize(_mix(thump, air), 0.75)


_SFX = {
    "whoosh": sfx_whoosh,
    "click": sfx_click,
    "pop": sfx_pop,
    "swoosh-up": sfx_swoosh_up,
    "ding": sfx_ding,
    "transition": sfx_transition,
}


# ---------------------------------------------------------------------------
# generate into a project's assets/
# ---------------------------------------------------------------------------
def generate(pdir: Path, *, force: bool = False,
             music_seconds: float = 32.0) -> dict:
    music_dir = pdir / "assets" / "music"
    sfx_dir = pdir / "assets" / "sfx"
    written = {"music": [], "sfx": []}

    bed = music_dir / "calm-corporate-bed.wav"
    if force or not bed.exists():
        _write_wav(bed, music_bed(dur=music_seconds), stereo=True)
        written["music"].append(bed.name)

    for name, fn in _SFX.items():
        path = sfx_dir / f"{name}.wav"
        if force or not path.exists():
            _write_wav(path, fn())
            written["sfx"].append(path.name)

    return written


def main(argv: list[str] | None = None) -> None:
    import argparse

    ap = argparse.ArgumentParser(
        prog="gen-sounds",
        description="Synthesize royalty-free music + SFX into a project's assets/.")
    ap.add_argument("name", help="studio project name")
    ap.add_argument("--force", action="store_true", help="overwrite existing files")
    ap.add_argument("--music-seconds", type=float, default=None,
                    help="music bed length; omit to fit the project's cut")
    ap.add_argument("--fit", action="store_true",
                    help="fit the music bed to the tight cut's duration")
    args = ap.parse_args(argv)

    pdir = require_project(args.name)
    secs = args.music_seconds
    if secs is None:
        # default: fit the bed to the cut when we can find one
        from .common import media_duration
        m = _pick_cut(pdir)
        secs = (media_duration(m) + 1.0) if m else 32.0
    step(f"Generating royalty-free audio for '{args.name}' (music ~{secs:.0f}s)")
    written = generate(pdir, force=args.force, music_seconds=secs)
    n = len(written["music"]) + len(written["sfx"])
    if not n:
        info("Nothing to do (files exist; use --force to overwrite).")
        return
    for kind in ("music", "sfx"):
        for f in written[kind]:
            info(f"  assets/{kind}/{f}")
    info("Remotion plays the first audio file in assets/ as a low background "
         "track (see `produce finalize`).")


def _pick_cut(pdir: Path) -> Path | None:
    """The most recent tight cut (or any raw video) to fit the bed to."""
    edits = pdir / "edits"
    tights = sorted(edits.glob("*.tight.mp4"),
                    key=lambda p: p.stat().st_mtime, reverse=True) \
        if edits.is_dir() else []
    if tights:
        return tights[0]
    raw = pdir / "raw"
    vids = [p for p in sorted(raw.iterdir())
            if p.is_file() and p.suffix.lower() in CONFIG.video_exts] \
        if raw.is_dir() else []
    return vids[0] if vids else None


if __name__ == "__main__":
    main()

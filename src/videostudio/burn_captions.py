"""Burn animated N-words-at-a-time captions into a video using FFmpeg + ASS.

This is the lightweight caption path (no Remotion needed) for quick previews.
It reads the word-level captions.json produced by generate_subtitles.py,
groups the words (default from config), writes an .ass subtitle file with a
simple pop-in + fade animation, and burns it into a new video. The source and
the trimmed clip are never modified -- output goes to previews/.

Language is irrelevant to the grouping: whatever words Whisper produced (en/tl/
ceb) are shown exactly as transcribed.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .common import (ffmpeg_bin, ffprobe_json, fail, info, load_brand,
                     read_json, run, step)
from .config import CONFIG

ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pop,{font},{size},&H00FFFFFF,&H00000000,{backcolour},-1,0,{borderstyle},{outline},{shadow},2,60,60,{marginv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _ts(seconds: float) -> str:
    """Seconds -> ASS timestamp H:MM:SS.cs (centiseconds)."""
    if seconds < 0:
        seconds = 0.0
    cs = int(round(seconds * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def _hex_to_ass(color: str) -> str:
    """#RRGGBB -> ASS &HAABBGGRR (opaque)."""
    c = color.lstrip("#")
    if len(c) != 6:
        return "&H00FFFFFF"
    r, g, b = c[0:2], c[2:4], c[4:6]
    return f"&H00{b}{g}{r}".upper()


def group_words(captions: list[dict], per: int) -> list[dict]:
    groups: list[dict] = []
    for i in range(0, len(captions), per):
        chunk = captions[i:i + per]
        text = " ".join(w["text"].strip() for w in chunk).strip()
        if not text:
            continue
        groups.append({
            "start": chunk[0]["startMs"] / 1000.0,
            "end": chunk[-1]["endMs"] / 1000.0,
            "text": text,
        })
    for g in groups:
        if g["end"] <= g["start"]:
            g["end"] = g["start"] + 0.4
    return groups


# Brand terms we lift into the highlight colour, like the keyword-box look in
# short-form captions. Longer phrases first so they win over their own words.
import re as _re

_KEYWORDS = [
    "Parcel Manager", "Central Hub", "parcellary data", "CAD datas", "CAD",
    "barangay", "Mankilam", "parcellary", "configure", "servers", "server",
    "cloud", "deploy", "sync", "syncing", "admin", "datas", "data",
]


def _highlight_keywords(text: str, colour: str) -> str:
    """Wrap brand keywords in the highlight colour (ASS inline override)."""
    white = "&H00FFFFFF&"
    for kw in _KEYWORDS:
        pat = _re.compile(rf"(?<![\\\w]){_re.escape(kw)}(?!\w)", _re.IGNORECASE)
        text = pat.sub(lambda m: f"{{\\1c{colour}&}}{m.group(0)}{{\\1c{white}}}",
                       text, count=1)
    return text


def build_ass(groups: list[dict], w: int, h: int, brand: dict | None) -> str:
    caps = (brand or {}).get("captions", {})
    size = int(caps.get("fontSize") or max(28, int(h * 0.055)))
    font = (brand or {}).get("typography", {}).get("caption", "Arial")
    active = _hex_to_ass(caps.get("activeWordColor", "#FFD400"))
    # Readability over ANY background (incl. white app UIs): draw a translucent
    # rounded-ish box behind the text (BorderStyle 3 + semi-transparent back).
    box = caps.get("box", True)
    borderstyle = 3 if box else 1
    # ASS colour is &HAABBGGRR; AA is TRANSPARENCY (00=opaque, FF=clear).
    backcolour = caps.get("boxColour", "&H66000000") if box else "&H00000000"
    outline = int(caps.get("outline", 6 if box else 3))   # box padding when box=on
    shadow = 0 if box else (2 if caps.get("shadow", True) else 0)
    marginv = int(h * float(caps.get("marginBottom", 0.06)))  # lower on screen

    lines = [ASS_HEADER.format(w=w, h=h, font=font, size=size,
                               borderstyle=borderstyle, backcolour=backcolour,
                               outline=outline, shadow=shadow, marginv=marginv)]
    # pop-in + fade (base colour white; brand keywords get the highlight colour)
    anim = (r"{\fad(120,100)\fscx74\fscy74"
            r"\t(0,140,\fscx106\fscy106)"
            r"\t(140,210,\fscx100\fscy100)\1c&H00FFFFFF&}")
    for g in groups:
        text = g["text"].replace("\n", " ").strip()
        text = _highlight_keywords(text, active)
        lines.append(
            f"Dialogue: 0,{_ts(g['start'])},{_ts(g['end'])},Pop,,0,0,0,,{anim}{text}"
        )
    return "\n".join(lines) + "\n"


def burn(video: Path, captions_json: Path, out: Path, *, words_per: int | None = None,
         brand_name: str | None = None) -> Path:
    words_per = words_per or CONFIG.defaults.words_per
    caps = read_json(captions_json)
    if not isinstance(caps, list) or not caps:
        fail(f"No captions found in {captions_json}")

    meta = ffprobe_json(video)
    vstream = next((s for s in meta.get("streams", [])
                    if s.get("codec_type") == "video"), None)
    if not vstream:
        fail(f"No video stream in {video}")
    w, h = int(vstream["width"]), int(vstream["height"])

    brand = load_brand(brand_name)

    groups = group_words(caps, words_per)
    step(f"Burning {len(groups)} caption groups ({words_per} words each) at {w}x{h}")

    out.parent.mkdir(parents=True, exist_ok=True)
    ass_path = out.with_suffix(".ass")
    ass_path.write_text(build_ass(groups, w, h, brand), encoding="utf-8")
    info(f"wrote {ass_path}")

    # Run ffmpeg from the output dir so the ASS filter gets a bare filename
    # (dodges Windows drive-letter ':' escaping inside -vf).
    cwd = str(out.parent)
    run([
        ffmpeg_bin(), "-y",
        "-i", str(video.resolve()),
        "-vf", f"ass={ass_path.name}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "copy",
        "-movflags", "+faststart",
        out.name,
    ], cwd=cwd)
    info(f"captioned video: {out}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Burn animated N-word captions into a video.")
    ap.add_argument("video", type=Path)
    ap.add_argument("captions_json", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--words", type=int, default=CONFIG.defaults.words_per)
    ap.add_argument("--brand", default=None)
    args = ap.parse_args()
    burn(args.video, args.captions_json, args.out,
         words_per=args.words, brand_name=args.brand)


if __name__ == "__main__":
    main()

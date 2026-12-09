"""davinci.py -- emit a DaVinci Resolve-openable project (FCPXML) from a cut.

Per AGENTS.md DaVinci Resolve is the edit surface. There are two ways we hand
Resolve a timeline:

* **Live** (:mod:`videostudio.resolve`, + the MCP server) -- drives a running
  Resolve through its scripting API so you can *talk to it*.
* **File** (this module) -- writes a self-contained **FCPXML** that Resolve
  imports by just opening it (`File > Import > Timeline`), with **no scripting
  enabled and Resolve need not even be running when we build it**. This is the
  reliable, offline deliverable.

The FCPXML carries:

* the tight, silence-trimmed master on the spine (video + its embedded audio),
  frame-aligned to the clip's real frame rate;
* the segment captions as native FCPXML ``<caption>`` elements, which Resolve
  imports as an **editable subtitle track** (text in Resolve, not burned in);
* any ``assets/music`` + ``assets/sfx`` files as connected audio clips.

The ``.srt`` is also copied next to the ``.fcpxml`` so you can one-click
re-import subtitles in Resolve if you prefer.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path
from xml.sax.saxutils import escape

from .common import ffprobe_json, info, media_duration, step, warn
from .config import CONFIG


# ---------------------------------------------------------------------------
# time helpers -- FCPXML wants rational seconds frame-aligned to the timebase
# ---------------------------------------------------------------------------
def _profile(video: Path) -> dict:
    meta = ffprobe_json(video)
    v = next((s for s in meta.get("streams", [])
              if s.get("codec_type") == "video"), {})
    a = next((s for s in meta.get("streams", [])
              if s.get("codec_type") == "audio"), {})
    w, h = int(v.get("width", 1920)), int(v.get("height", 1080))
    fr = v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1"
    try:
        num, den = (int(x) for x in fr.split("/"))
        fps = (num / den) if den else 30.0
    except (ValueError, ZeroDivisionError):
        fps = 30.0
    dur = float(meta.get("format", {}).get("duration", 0) or 0)
    arate = int(a.get("sample_rate", 48000) or 48000)
    achan = int(a.get("channels", 2) or 2)
    return {"w": w, "h": h, "fps": round(fps, 5), "dur": dur,
            "arate": arate, "achan": achan, "has_audio": bool(a)}


def _timebase(fps: float) -> tuple[int, int]:
    """Return (num, den) for a frameDuration like 1001/30000 (29.97) or 1/30."""
    common = {23.976: (1001, 24000), 29.97: (1001, 30000),
              59.94: (1001, 60000), 24.0: (1, 24), 25.0: (1, 25),
              30.0: (1, 30), 50.0: (1, 50), 60.0: (1, 60)}
    key = round(fps, 2)
    for k, v in common.items():
        if abs(k - key) < 0.02:
            return v
    return (1, int(round(fps)))


def _secs_to_rational(t: float, tb: tuple[int, int]) -> str:
    """Snap *t* seconds to the frame grid and render as 'N/Ds'."""
    num, den = tb                      # frameDuration = num/den seconds
    frame_len = num / den
    frames = round(t / frame_len)
    # time = frames * num/den  => (frames*num)/den s
    n = frames * num
    return f"{n}/{den}s" if den != 1 else f"{n}s"


# ---------------------------------------------------------------------------
# captions (from the .srt)
# ---------------------------------------------------------------------------
_SRT_TIME = re.compile(
    r"(\d\d):(\d\d):(\d\d)[,.](\d\d\d)\s*-->\s*(\d\d):(\d\d):(\d\d)[,.](\d\d\d)")


def _parse_srt(srt: Path) -> list[tuple[float, float, str]]:
    out: list[tuple[float, float, str]] = []
    if not srt or not srt.is_file():
        return out
    block: list[str] = []
    for line in srt.read_text(encoding="utf-8").splitlines() + [""]:
        if line.strip() == "":
            if block:
                m = next((_SRT_TIME.search(b) for b in block
                          if _SRT_TIME.search(b)), None)
                if m:
                    g = list(map(int, m.groups()))
                    start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
                    end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
                    txt = " ".join(b for b in block
                                   if not _SRT_TIME.search(b)
                                   and not b.strip().isdigit()).strip()
                    if txt:
                        out.append((start, end, txt))
                block = []
        else:
            block.append(line)
    return out


def _audio_assets(pdir: Path, subfolder: str) -> list[Path]:
    d = pdir / "assets" / subfolder
    if not d.is_dir():
        return []
    return sorted(p for p in d.iterdir()
                  if p.is_file() and p.suffix.lower() in CONFIG.audio_exts)


# ---------------------------------------------------------------------------
# FCPXML assembly
# ---------------------------------------------------------------------------
def _uri(path: Path) -> str:
    return Path(path).resolve().as_uri()


def export_fcpxml(video: Path, out: Path, pdir: Path, *,
                  srt: Path | None = None,
                  project_name: str | None = None) -> Path:
    """Write a DaVinci-importable FCPXML for *video* to *out* (.fcpxml)."""
    p = _profile(video)
    tb = _timebase(p["fps"])
    fd = f"{tb[0]}/{tb[1]}s" if tb[1] != 1 else f"{tb[0]}s"
    name = project_name or video.stem
    total = _secs_to_rational(p["dur"], tb)

    caps = _parse_srt(srt) if srt else []
    music = _audio_assets(pdir, "music")
    sfx = _audio_assets(pdir, "sfx")

    step(f"Writing DaVinci FCPXML for '{name}'")

    L: list[str] = []
    L.append('<?xml version="1.0" encoding="UTF-8"?>')
    L.append('<!DOCTYPE fcpxml>')
    L.append('<fcpxml version="1.8">')
    L.append('  <resources>')
    L.append(f'    <format id="r1" name="FFVideoFormat" frameDuration="{fd}" '
             f'width="{p["w"]}" height="{p["h"]}"/>')
    # main video asset (carries its own audio)
    L.append(
        f'    <asset id="a1" name="{escape(video.stem)}" src="{_uri(video)}" '
        f'start="0s" duration="{total}" hasVideo="1" format="r1" '
        f'hasAudio="{1 if p["has_audio"] else 0}" '
        f'audioSources="{1 if p["has_audio"] else 0}" '
        f'audioChannels="{p["achan"]}" audioRate="{p["arate"]}"/>')
    # audio-only assets (music / sfx)
    extra = []
    for idx, f in enumerate(music + sfx, start=2):
        aid = f"a{idx}"
        adur = _secs_to_rational(media_duration(f) or 0.0, tb)
        L.append(
            f'    <asset id="{aid}" name="{escape(f.stem)}" src="{_uri(f)}" '
            f'start="0s" duration="{adur}" hasVideo="0" hasAudio="1" '
            f'audioSources="1" audioChannels="2" audioRate="48000"/>')
        extra.append((aid, f, adur, f in set(music)))

    L.append('  </resources>')
    L.append('  <library>')
    L.append(f'    <event name="{escape(name)}">')
    L.append(f'      <project name="{escape(name)}">')
    L.append(f'        <sequence format="r1" duration="{total}" '
             f'tcStart="0s" tcFormat="NDF">')
    L.append('          <spine>')
    # main clip on the spine
    L.append(f'            <asset-clip ref="a1" offset="0s" name="{escape(name)}" '
             f'duration="{total}" format="r1" tcFormat="NDF">')

    # captions as children of the main clip (lane 1 => subtitle track)
    for i, (start, end, txt) in enumerate(caps, start=1):
        off = _secs_to_rational(start, tb)
        dur = _secs_to_rational(max(end - start, 1 / 30), tb)
        sid = f"ts{i}"
        L.append(
            f'              <caption lane="1" offset="{off}" name="caption {i}" '
            f'duration="{dur}" role="iTT?captionFormat=ITT.en">')
        L.append(f'                <text><text-style ref="{sid}">'
                 f'{escape(txt)}</text-style></text>')
        L.append(f'                <text-style-def id="{sid}">')
        L.append('                  <text-style font="Helvetica" fontSize="36" '
                 'fontColor="1 1 1 1" bold="0"/>')
        L.append('                </text-style-def>')
        L.append('              </caption>')

    # music / sfx as connected clips (negative lanes = audio below)
    for lane, (aid, f, adur, is_music) in enumerate(extra, start=1):
        L.append(
            f'              <asset-clip ref="{aid}" lane="-{lane}" offset="0s" '
            f'name="{escape(f.stem)}" duration="{adur}" audioRole="'
            f'{"music" if is_music else "effects"}"/>')

    L.append('            </asset-clip>')
    L.append('          </spine>')
    L.append('        </sequence>')
    L.append('      </project>')
    L.append('    </event>')
    L.append('  </library>')
    L.append('</fcpxml>')

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    info(f"FCPXML: {CONFIG.rel(out)}  "
         f"({len(caps)} captions, {len(extra)} audio clips)")

    # drop the .srt beside it for one-click subtitle re-import
    if srt and srt.is_file():
        side = out.with_suffix(".srt")
        if side.resolve() != srt.resolve():
            shutil.copy2(srt, side)
            info(f"subtitles beside project: {CONFIG.rel(side)}")
    if not caps:
        warn("No captions found; import the .srt in Resolve if you want text.")
    return out


# ---------------------------------------------------------------------------
# convenience: build straight from a project's pipeline output
# ---------------------------------------------------------------------------
def _pick_master(pdir: Path) -> Path | None:
    edits = pdir / "edits"
    if not edits.is_dir():
        return None
    vids = [p for p in edits.iterdir()
            if p.is_file() and p.suffix.lower() in CONFIG.video_exts]
    if not vids:
        return None
    tight = [p for p in vids if ".tight" in p.name]
    return max(tight or vids, key=lambda p: p.stat().st_mtime)


def _pick_srt(pdir: Path, master: Path) -> Path | None:
    tdir = pdir / "transcripts"
    if not tdir.is_dir():
        return None
    stem = master.stem[:-6] if master.stem.endswith(".tight") else master.stem
    cand = tdir / f"{stem}.srt"
    if cand.is_file():
        return cand
    srts = sorted(tdir.glob("*.srt"), key=lambda p: p.stat().st_mtime)
    return srts[-1] if srts else None


def build_from_project(project_name: str, pdir: Path) -> Path:
    master = _pick_master(pdir)
    if master is None:
        raise FileNotFoundError(
            f"No cut in {CONFIG.rel(pdir / 'edits')}; run 'produce edit "
            f"{project_name}' first.")
    srt = _pick_srt(pdir, master)
    out = pdir / "output" / f"{master.stem}.fcpxml"
    return export_fcpxml(master, out, pdir, srt=srt, project_name=project_name)

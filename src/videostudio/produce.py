"""produce.py -- unified CLI for the AI Video Studio.

Commands:
    init        create an isolated project workspace
    add         copy an external recording into the project's raw/ folder
    transcribe  raw video -> audio -> multilingual transcript + SRT + captions
    edit        the full cut: trim dead silence -> transcribe -> animated
                captions -> a ready-to-open DaVinci Resolve project (FCPXML;
                open it, do the last tweaks, export)
    resolve     hand the cut to DaVinci Resolve -- live via scripting, or
                --file for an FCPXML you open manually
    demo        quick test on a short window (trim -> transcribe -> captions)
    info        inspect a project's media and transcript status

Defaults and paths are config-driven (see videostudio/config.py and
[tool.videostudio] in pyproject.toml); nothing here is hard-coded.

Run:  uv run produce <command> --help
"""
from __future__ import annotations

import argparse
import datetime as _dt
import shutil
from pathlib import Path

from .burn_captions import burn
from .common import (fail, info, media_duration, project_dir, read_json,
                     require_project, step, warn, write_json)
from .config import CONFIG
from .davinci import build_from_project, export_fcpxml
from .extract_audio import extract_audio
from .generate_subtitles import generate
from .silence import trim_silence
from .transcribe import transcribe_file
from .trim_video import trim


# ---------------------------------------------------------------------------
# init
# ---------------------------------------------------------------------------
def cmd_init(args: argparse.Namespace) -> None:
    pdir = project_dir(args.name)
    if pdir.exists() and any(pdir.iterdir()):
        fail(f"'{pdir}' already exists and is not empty. Pick another name.")
    step(f"Creating project '{args.name}'")
    for sub in CONFIG.subdirs:
        (pdir / sub).mkdir(parents=True, exist_ok=True)

    project = {
        "name": args.name,
        "created": _dt.date.today().isoformat(),
        "brand": args.brand,
        "format": args.format,
        "language": args.language,   # null => auto-detect
        "stages": {
            "audio_extracted": False,
            "transcribed": False,
            "reviewed": False,
            "edited": False,
        },
    }
    write_json(pdir / "project.json", project)
    info(f"Project ready at {CONFIG.rel(pdir)}")
    info(f"Next: drop your recording in {CONFIG.rel(pdir / 'raw')}, then run:")
    info(f"    uv run produce edit {args.name}")


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _find_source(pdir: Path, explicit: str | None) -> Path:
    raw = pdir / "raw"
    if explicit:
        p = Path(explicit)
        if not p.is_absolute():
            p = raw / explicit
        if not p.is_file():
            fail(f"Source file not found: {p}")
        return p
    candidates = sorted(
        p for p in raw.iterdir()
        if p.is_file() and p.suffix.lower() in CONFIG.media_exts
    )
    if not candidates:
        fail(f"No media found in {CONFIG.rel(raw)}. Put your recording there first.")
    if len(candidates) > 1:
        warn(f"Multiple files in raw/; using the first: {candidates[0].name}")
        warn("Pass --source <filename> to choose a specific one.")
    return candidates[0]


# ---------------------------------------------------------------------------
# transcribe
# ---------------------------------------------------------------------------
def cmd_transcribe(args: argparse.Namespace) -> None:
    pdir = require_project(args.name)
    project = read_json(pdir / "project.json")
    language = args.language or project.get("language") or None

    src = _find_source(pdir, args.source)
    info(f"source recording: {src}")

    wav = pdir / "audio" / f"{src.stem}.wav"
    extract_audio(src, wav)

    tjson = pdir / "transcripts" / f"{src.stem}.json"
    transcribe_file(wav, tjson, engine=args.engine, model_size=args.model,
                    device=args.device, language=language)
    generate(tjson)

    project["stages"]["audio_extracted"] = True
    project["stages"]["transcribed"] = True
    project["source"] = src.name
    write_json(pdir / "project.json", project)

    step("Transcription complete")
    info(f"Review/correct: {tjson}")
    info(f"Subtitles:      {tjson.with_suffix('.srt')}")
    info(f"Word captions:  {tjson.with_suffix('.captions.json')}")


# ---------------------------------------------------------------------------
# add
# ---------------------------------------------------------------------------
def cmd_add(args: argparse.Namespace) -> None:
    pdir = require_project(args.name)
    src = Path(args.path)
    if not src.is_file():
        fail(f"File not found: {src}")
    dst = pdir / "raw" / src.name
    if dst.exists() and not args.force:
        fail(f"{dst} already exists. Use --force to overwrite the copy.")
    step(f"Copying {src.name} -> {dst}")
    shutil.copy2(src, dst)          # copy; the original is never touched
    info(f"added: {dst}")
    info(f"Next:  uv run produce edit {args.name}")


# ---------------------------------------------------------------------------
# edit -- the full cut, ending in a DaVinci Resolve-ready project (FCPXML)
# ---------------------------------------------------------------------------
def cmd_edit(args: argparse.Namespace) -> None:
    pdir = require_project(args.name)
    project = read_json(pdir / "project.json")
    language = args.language or project.get("language") or None
    brand = args.brand or project.get("brand")

    src = _find_source(pdir, args.source)
    info(f"source recording: {src}")
    base = src.stem

    # 1. optional trim to a window first (keeps long recordings manageable)
    working = src
    if args.seconds is not None:
        clip = pdir / "edits" / f"{base}.clip.mp4"
        trim(src, clip, start=args.start, duration=args.seconds)
        working = clip
        base = clip.stem

    # 2. cut the dead silence -> a tight, attention-holding master
    if args.no_silence:
        tight = working
    else:
        tight = pdir / "edits" / f"{base}.tight.mp4"
        trim_silence(working, tight)

    # 3. audio from the tight clip (so caption timing matches the cut)
    wav = pdir / "audio" / f"{base}.wav"
    extract_audio(tight, wav)

    # 4. transcribe + subtitles/captions
    tjson = pdir / "transcripts" / f"{base}.json"
    transcribe_file(wav, tjson, engine=args.engine, model_size=args.model,
                    device=args.device, language=language)
    srt, caps = generate(tjson)

    # 5. quick animated-caption preview (instant share / review)
    preview = pdir / "previews" / f"{base}.captioned.mp4"
    burn(tight, caps, preview, words_per=args.words, brand_name=brand)

    # 6. the deliverable: a DaVinci Resolve-openable project (FCPXML) opened
    #    straight to the last edit -- clean master on the spine + the captions
    #    as an editable subtitle track + any assets/music|sfx on audio lanes.
    fcpxml = pdir / "output" / f"{base}.fcpxml"
    export_fcpxml(tight, fcpxml, pdir, srt=srt, project_name=args.name)

    project["stages"].update(audio_extracted=True, transcribed=True, edited=True)
    project["source"] = src.name
    write_json(pdir / "project.json", project)

    step("Edit ready")
    info(f"Open in DaVinci Resolve (File > Import > Timeline): {fcpxml}")
    info(f"Captioned preview: {preview}")
    info(f"Transcript to review (never auto-translate): {tjson}")
    info(f"Editable subtitles: {srt}")
    info(f"For live, conversational edits instead: uv run produce resolve {args.name}")
    warn("Captions are auto-generated -- review the transcript before publishing.")


# ---------------------------------------------------------------------------
# resolve -- hand the cut to DaVinci Resolve as an openable, editable timeline
# ---------------------------------------------------------------------------
def cmd_resolve(args: argparse.Namespace) -> None:
    pdir = require_project(args.name)
    # imported lazily so the rest of the CLI works without the Resolve API.
    from .resolve import ResolveError, build_timeline
    if not args.file:
        try:
            summary = build_timeline(args.name, pdir, timeline_name=args.timeline)
        except ResolveError as exc:
            warn(f"Live Resolve unavailable: {exc}")
            warn("Falling back to an FCPXML you can open directly.")
        else:
            step("DaVinci Resolve timeline built live")
            for k, v in summary.items():
                info(f"  {k}: {v}")
            info("Switch to Resolve's Edit page -- captions are editable subtitles.")
            info("For conversational edits: uv run resolve-mcp")
            return
    out = build_from_project(args.name, pdir)
    step("DaVinci Resolve project ready (FCPXML)")
    info(f"Open in Resolve:  File > Import > Timeline  ->  {out}")


# ---------------------------------------------------------------------------
# finalize -- one double-clickable final video (music + captions + overlays)
# ---------------------------------------------------------------------------
def cmd_finalize(args: argparse.Namespace) -> None:
    pdir = require_project(args.name)
    from .finalize import finalize
    try:
        out = finalize(args.name, pdir)
    except FileNotFoundError as exc:
        fail(str(exc))
    step("Final video ready")
    info(f"Double-click to watch:  {out}")


# ---------------------------------------------------------------------------
# demo -- quick end-to-end test on a short window
# ---------------------------------------------------------------------------
def cmd_demo(args: argparse.Namespace) -> None:
    # demo is just edit with a default short window and silence trim on.
    if args.seconds is None:
        args.seconds = 120.0
    cmd_edit(args)


# ---------------------------------------------------------------------------
# info
# ---------------------------------------------------------------------------
def cmd_info(args: argparse.Namespace) -> None:
    pdir = require_project(args.name)
    project = read_json(pdir / "project.json")
    step(f"Project '{args.name}'")
    for k, v in project.items():
        print(f"  {k}: {v}")
    raw = pdir / "raw"
    media = [p for p in raw.iterdir()
             if p.is_file() and p.suffix.lower() in CONFIG.media_exts]
    print(f"\n  raw media ({len(media)}):")
    for m in media:
        dur = media_duration(m)
        print(f"    - {m.name}  ({dur:.1f}s)" if dur else f"    - {m.name}")


# ---------------------------------------------------------------------------
# phase placeholders (stable interface, not yet implemented)
# ---------------------------------------------------------------------------
def cmd_not_yet(phase: str):
    def _run(args: argparse.Namespace) -> None:
        fail(f"'{args.command}' arrives in {phase}. "
             "Available now: init, add, transcribe, edit, demo, info.")
    return _run


# ---------------------------------------------------------------------------
# argument parsing (defaults sourced from config)
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    d = CONFIG.defaults
    ap = argparse.ArgumentParser(
        prog="produce", description="AI Video Studio pipeline.")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="create a new project workspace")
    p.add_argument("name")
    p.add_argument("--brand", default=d.brand,
                   help="branding preset (brands/<brand>.json)")
    p.add_argument("--format", default=d.format,
                   choices=["shorts", "landscape", "square", "portrait"])
    p.add_argument("--language", default=d.language or None,
                   help="default language code (en/tl/ceb); omit to auto-detect")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("transcribe", help="audio + multilingual transcript + SRT")
    p.add_argument("name")
    p.add_argument("--source", default=None, help="specific file in raw/")
    p.add_argument("--engine", default=d.engine)
    p.add_argument("--model", default=d.model, help="tiny|base|small|medium|large-v3")
    p.add_argument("--device", default=d.device, choices=["cpu", "cuda"])
    p.add_argument("--language", default=d.language or None, help="override project language")
    p.set_defaults(func=cmd_transcribe)

    p = sub.add_parser("add", help="copy a recording into the project's raw/ folder")
    p.add_argument("name")
    p.add_argument("path", help="path to the source video")
    p.add_argument("--force", action="store_true", help="overwrite if already copied")
    p.set_defaults(func=cmd_add)

    def _edit_args(parser: argparse.ArgumentParser) -> None:
        parser.add_argument("name")
        parser.add_argument("--source", default=None, help="specific file in raw/")
        parser.add_argument("--seconds", type=float, default=None,
                            help="trim to a window of N seconds first (default: whole file)")
        parser.add_argument("--start", type=float, default=0.0, help="window start offset")
        parser.add_argument("--no-silence", action="store_true",
                            help="skip dead-silence trimming")
        parser.add_argument("--words", type=int, default=d.words_per,
                            help="words per animated caption")
        parser.add_argument("--model", default=d.model, help="tiny|base|small|medium|large-v3")
        parser.add_argument("--device", default=d.device, choices=["cpu", "cuda"])
        parser.add_argument("--engine", default=d.engine)
        parser.add_argument("--language", default=d.language or None, help="force language")
        parser.add_argument("--brand", default=None, help="caption style preset")

    p = sub.add_parser("edit",
                       help="full cut -> DaVinci Resolve FCPXML (open for the last edit)")
    _edit_args(p)
    p.set_defaults(func=cmd_edit)

    p = sub.add_parser("demo", help="quick 120s test cut with captions")
    _edit_args(p)
    p.set_defaults(func=cmd_demo)

    p = sub.add_parser("info", help="show project status and media")
    p.add_argument("name")
    p.set_defaults(func=cmd_info)

    p = sub.add_parser(
        "resolve",
        help="build a DaVinci Resolve timeline from the cut (Resolve must be running)")
    p.add_argument("name")
    p.add_argument("--timeline", default=None, help="timeline name override")
    p.add_argument("--file", action="store_true",
                   help="write an FCPXML to open manually (skip live scripting)")
    p.set_defaults(func=cmd_resolve)

    p = sub.add_parser(
        "finalize",
        help="composite music + captions + Remotion overlays -> one FINAL mp4 + launchers")
    p.add_argument("name")
    p.set_defaults(func=cmd_finalize)

    for name, phase in (("prepare", "a later phase"), ("render", "a later phase")):
        p = sub.add_parser(name, help=f"(not implemented -- {phase})")
        p.add_argument("name")
        p.set_defaults(func=cmd_not_yet(phase))

    return ap


def main() -> None:
    ap = build_parser()
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

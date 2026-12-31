---
name: video-studio
description: Entry point for any AI Video Studio task (transcribe, correct, edit, render a marketing/demo/educational video in this repo). Use when the user mentions a video project, a recording, captions, or produce.py. Routes to the right sub-skill and enforces the production SOP.
---

# Video Studio orchestrator

Local-first, human-in-the-loop video production. **Prioritize a working video
over architecture.** Build one phase at a time; test and report limits.

## First, orient
- Projects live in `workspace/projects/<name>/` (raw/ audio/ transcripts/ edits/
  assets/ previews/ output/ + project.json).
- The project is a uv package; the CLI is `uv run produce <command>`. Commands:
  `init`, `add`, `transcribe`, `edit`, `finalize`, `demo`, `info`. `edit` is the
  full cut (trim dead silence → transcribe → **stage the cut, captions, brand
  and overlays into the Remotion project**). `finalize` renders the staged
  `StudioVideo` composition → `output/*.FINAL.mp4`. `prepare` is planned.
- **Remotion is the single edit/render surface** — never re-introduce DaVinci
  Resolve or Kdenlive. Preview with `cd remotion && npm start`.
- Status and plan: `docs/ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/PRODUCTION-SOP.md`.

## Route the request
Operator skills (run the pipeline):
- "transcribe / caption / subtitles from a recording" → **transcribe-video** skill.
- "fix / review / clean the transcript" → **correct-transcript** skill.
- "what to cut / hooks / overlays / clips" → **editing-plan** skill (writes
  `edits/overlays.json` + `editing-plan.json`).
- "render / animate / Remotion / preview / final video" → `produce edit` then
  `produce finalize`; tune the look in `remotion/src/` (see `remotion/README.md`
  and `docs/FINISHING-PATTERN.md`).

Director skills (shape the creative look & structure):
- "style / look / vibe / direction / animation feel" → **style-direction** skill
  (picks/defines `styles/<style>.json`).
- "Apple / minimal / premium / cleaner / less busy" → **apple-design** skill.
- "slides / title cards / big text / stat reveal / kinetic text" → **slides** skill.
- "montage / sizzle reel / b-roll + music / no talking head" → **montage** skill.
- "voiceover / VO / narration / me talking over / voice clone" → **voiceover** skill.

The creative layer: **brand** (`brands/`, who) × **style** (`styles/`, how it
moves) × **format** (aspect ratio) × **banks** (`banks/` b-roll, sfx, icons —
dictionaries the AI scans). See `styles/STYLE.md` and `banks/README.md`.

## Non-negotiable rules
- Preserve the speaker's **original language**; never auto-translate.
- Source media is **immutable** — always write to new paths.
- Never upload private recordings/transcripts externally without explicit OK.
- AI editing output is a **proposal**; a human approves every cut.
- Quote any path with spaces in shell commands.

## Before running anything
If FFmpeg is missing or `uv sync` has not been run, point to `docs/SETUP.md`
rather than guessing. Confirm the project exists with `uv run produce info <name>`.
Studio settings (paths, defaults, silence thresholds) live in
`[tool.videostudio]` in `pyproject.toml`, overridable via `VIDEOSTUDIO_*` env vars.

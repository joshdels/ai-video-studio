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
  `init`, `add`, `transcribe`, `edit`, `demo`, `info`. `edit` is the full cut
  (trim dead silence → transcribe → animated captions → a Kdenlive-ready
  `.kdenlive` project in `output/`). `prepare`/`render` are planned.
- Status and plan: `docs/ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/PRODUCTION-SOP.md`.

## Route the request
- "transcribe / caption / subtitles from a recording" → **transcribe-video** skill.
- "fix / review / clean the transcript" → **correct-transcript** skill.
- "what to cut / hooks / overlays / clips" → **editing-plan** skill (Phase 4).
- "render / animate / Remotion" → Phase 2+, not built yet; say so and point to
  `remotion/README.md` and `docs/ROADMAP.md`.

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

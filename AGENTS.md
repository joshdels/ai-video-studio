# AGENTS.md — guidance for AI assistants working in this repo

This is an **internal marketing production system**, not a commercial product.
Prioritize a working video over sophisticated architecture.

## Do
- Keep it local-first. KISS, DRY, separation of concerns.
- Use `pathlib`; handle Windows paths with spaces (repo lives in `D:\1. PROJECT\`).
- Preserve the speaker's original language — never auto-translate.
- Treat source media as immutable; always write to new paths.
- Build incrementally, one phase at a time. Test each stage and report limits.
- Route transcription through the `TranscriptionEngine` interface in
  `src/videostudio/transcribe.py` so models stay swappable.
- The code is a uv package under `src/videostudio/`; run it with `uv run
  produce ...`. Add deps to `pyproject.toml` (`uv add`), never a requirements file.
- Don't hard-code paths, folder names, extensions or defaults: read them from
  `videostudio.config.CONFIG` (`[tool.videostudio]` + `VIDEOSTUDIO_*` env).

## Don't build
A SaaS platform, database, auth, FastAPI backend, custom web dashboard, or a
complex visual editor. Remotion Studio + Kdenlive are enough for preview/edit.

## Privacy
Never upload private recordings or transcripts to external services without the
user's explicit permission. Never commit raw media, outputs, models, or secrets.

## Current status
Working: `init`, `add`, `transcribe`, `edit`, `demo`, `info`, `resolve`,
`gen-sounds`. **DaVinci Resolve is the edit surface** (Kdenlive support was
removed). The `edit` cut trims dead silence → transcribes → burns an animated-
caption preview → emits a **DaVinci Resolve-openable `.fcpxml`** (tight master on
the spine, the `.srt` as an editable caption/subtitle track, `assets/music|sfx`
on audio lanes). Two ways to reach Resolve: the `.fcpxml` opens directly with no
scripting (`produce resolve <p> --file`), or `produce resolve <p>` + the
conversational MCP server (`uv run resolve-mcp`, registered in `.mcp.json`)
drive a running Resolve live. `gen-sounds <p>` synthesizes royalty-free music +
SFX into `assets/` (we never ship licensed audio). `finalize <p>` composites
captions + fitted/ducked music + SFX + Remotion animated overlays into one
double-clickable `output/*.FINAL.mp4` (+ `.cmd` launchers). **The finishing
recipe every new walkthrough follows is `docs/FINISHING-PATTERN.md`** (brand tone:
deep green `#0B6E4F` + amber `#F4A300`; captions, music, SFX, Remotion overlays —
note the alpha gotcha documented there). See also `docs/DAVINCI.md`. Motion
graphics depth, AI editorial, and a one-shot renderer are planned (docs/ARCHITECTURE.md). The project-operator workflow lives in Claude skills
under `.claude/skills/` — see `.claude/skills/README.md`.

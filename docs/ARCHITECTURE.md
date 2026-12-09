# Architecture

Local-first, modular, human-in-the-loop. No server, database, or cloud.

## Data flow (`edit` cut)
```
raw/<video>              source recording (never modified)
   | silence.py          (FFmpeg silencedetect -> trim/concat speech)
edits/<name>.tight.mp4   dead silence removed; attention-holding master
   | extract_audio.py    (FFmpeg)
audio/<name>.wav         16 kHz mono PCM
   | transcribe.py       (pluggable engine -> faster-whisper)
transcripts/<name>.json  normalized segments + word timestamps
   | generate_subtitles.py
transcripts/<name>.srt / .captions.json   subtitles + word-level captions
   | burn_captions.py    (FFmpeg + ASS, pop-in/fade preview)
previews/<name>.captioned.mp4
   | davinci.py          (FCPXML: clean master + editable captions + music/SFX)
output/<name>.fcpxml     open in DaVinci Resolve for the last edit, then export
   |                     (or drive Resolve live: resolve.py + resolve_mcp.py)
```
`transcribe` runs just the raw→audio→transcript middle stretch. All paths,
extensions and defaults come from `videostudio/config.py` (`[tool.videostudio]`
in pyproject.toml, overridable via `VIDEOSTUDIO_*`); the project root is
discovered dynamically so nothing bakes in an absolute path.

## Key design choices
- **Pluggable transcription.** `transcribe.py` defines a `TranscriptionEngine`
  interface. Swapping in a Philippine-language fine-tuned model = one new class,
  no pipeline changes.
- **Normalized transcript JSON** is the contract every downstream stage reads.
- **Isolated project workspaces** under `workspace/projects/<name>/` so stages
  can run independently and re-running one doesn't redo the others.
- **Source media is immutable.** Every tool writes to a new path.
- **Config-driven, relative paths.** `videostudio/config.py` resolves one
  `CONFIG` from built-in defaults → `[tool.videostudio]` → `VIDEOSTUDIO_*` env.
  No module hard-codes a path, extension or default.
- **DaVinci Resolve is the edit surface** (no custom editor, per AGENTS.md). The
  pipeline seeds a project — as an FCPXML you open, or live via Resolve's
  scripting API + an MCP server you can talk to — and the human does the final
  cut and export.
- `videostudio/common.py` holds shared path/FFmpeg/JSON helpers (DRY).

## Phase map
- Phase 1 (done): foundation + transcription + silence-trim + ASS captions +
  DaVinci Resolve export (FCPXML + live MCP); CLI init/add/transcribe/edit/
  demo/info/resolve/gen-sounds
- Phase 2: Remotion animated captions
- Phase 3: motion graphics components
- Phase 4: AI editorial assistant -> `edits/editing-plan.json`
- Phase 5: unified render CLI + branding application

## Languages
English and Tagalog: well supported by Whisper. Cebuano/Bisaya: best-effort,
flagged at runtime, always reviewed by a human.

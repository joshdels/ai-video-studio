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
   | studio.py           (stage cut + captions + brand + overlays into Remotion)
remotion/public/<name>/  the cut, copied for Remotion to load
remotion/props/<name>.json   captions, brand, overlays, geometry (props)
   | npx remotion render StudioVideo   (produce finalize <name>)
output/<name>.FINAL.mp4   the finished, double-clickable video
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
- **Remotion is the edit/render surface** (no custom editor, per AGENTS.md). The
  pipeline stages the cut, captions, brand and overlays as props for one
  `StudioVideo` composition; the human previews live in Remotion Studio and
  `finalize` renders the final MP4. `studio.py` only prepares inputs and drives
  the render — all compositing lives in `remotion/src/`.
- `videostudio/common.py` holds shared path/FFmpeg/JSON helpers (DRY).

## Phase map
- Phase 1 (done): foundation + transcription (faster-whisper) + silence-trim +
  word captions; CLI init/add/transcribe/edit/finalize/demo/info/gen-sounds
- Phase 2 (done): Remotion as the edit/render surface — `StudioVideo` composites
  the cut, word captions, brand cards and overlays; `finalize` renders it
- Phase 3: richer motion-graphics components (icons, transitions, animated nums)
- Phase 4: AI editorial assistant -> `edits/editing-plan.json` + `overlays.json`
- Phase 5: one-shot render CLI across brands/formats

## Languages
English and Tagalog: well supported by Whisper. Cebuano/Bisaya: best-effort,
flagged at runtime, always reviewed by a human.

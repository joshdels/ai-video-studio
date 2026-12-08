---
name: transcribe-video
description: Transcribe a recording in this repo into transcript JSON, SRT, and word-level captions using produce.py. Use when the user wants captions/subtitles/a transcript, mentions Whisper, or multilingual (English/Tagalog/Bisaya) speech-to-text.
---

# Transcribe a video (Phase 1)

## Steps
1. Ensure a project exists (or create one):
   ```
   uv run produce init <name> --brand topmap --format shorts
   ```
2. Confirm the recording is in `workspace/projects/<name>/raw/`.
3. Run transcription:
   ```
   uv run produce transcribe <name>
   ```
   Useful flags:
   - `--language en|tl|ceb` — force language (omit to auto-detect)
   - `--model tiny|base|small|medium|large-v3` — speed vs. accuracy
   - `--device cpu|cuda` — GPU optional
   - `--source <file>` — pick a specific file in raw/

## Outputs (in transcripts/)
- `<name>.json` — normalized segments + word timestamps (the contract)
- `<name>.txt` — plain transcript
- `<name>.srt` — subtitles
- `<name>.captions.json` — word-level, Remotion-ready

## Language notes (report these to the user)
- English & Tagalog: well supported.
- Cebuano/Bisaya: **best-effort** — the tool warns at runtime; always review.
  Suggest `--model large-v3` and manual correction (correct-transcript skill).

## After
Tell the user to review `transcripts/<name>.json`, and offer the
**correct-transcript** skill. Never translate the content.

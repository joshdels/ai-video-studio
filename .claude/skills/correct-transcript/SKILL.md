---
name: correct-transcript
description: Review and correct a generated transcript in this repo — fix mis-hearings, technical terms, company names, and punctuation while preserving the original spoken language and timestamps. Use after transcription or when the user says the transcript has errors.
---

# Correct a transcript (Phase 1)

Follow `prompts/transcript-correction.md`. Edit `transcripts/<name>.json`.

## Rules (strict)
- Preserve the **original spoken language**; keep code-switching as spoken.
- Change `text` fields only — never touch `start`/`end`/`words` timing.
- Fix only mis-hearings, punctuation, casing, and technical terms. Do not add,
  remove, or rephrase the speaker's ideas.
- Enforce the glossary: **TopMap Solutions**, GIS, QGIS, LiDAR, orthophoto,
  geospatial, cadastral, UAV/drone.

## Workflow
1. Read `transcripts/<name>.json`.
2. Propose a short bullet list of every change for the user to review.
3. On approval, apply edits to the JSON (keep valid JSON, UTF-8).
4. Regenerate derived files so SRT/captions match:
   ```
   uv run python -m videostudio.generate_subtitles "workspace/projects/<name>/transcripts/<name>.json"
   ```

Output of this step is reviewable before anything downstream uses it.

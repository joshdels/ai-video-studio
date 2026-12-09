# Production SOP

Standard operating procedure for producing one video. A teammate should be able
to follow this without writing code. (Stages 8+ arrive in later phases.)

## Available now
1. **Record** your footage.
2. **Create the project**
   ```
   uv run produce init my-video --brand topmap --format shorts
   ```
3. **Add the recording** to `workspace/projects/my-video/raw/`
   (or `uv run produce add my-video /path/to/file.mp4`).
4. *(optional)* Add music/SFX to `assets/music` and `assets/sfx` — either drop
   your own licensed files, or run `uv run gen-sounds my-video` for a
   royalty-free set. They land on audio lanes in the DaVinci project.
5. **Run the edit cut** — trims dead silence, transcribes, burns an animated
   caption preview, and builds the DaVinci Resolve project (`.fcpxml`):
   ```
   uv run produce edit my-video
   ```
   - Auto-detects language. Force with `--language en|tl|ceb`.
   - Faster: `--model base`. Better quality: `--model large-v3`.
   - Keep pauses: `--no-silence`. Limit to a window: `--seconds 120`.
6. **Review & correct** `transcripts/my-video.tight.json` and `.srt`.
   Use `prompts/transcript-correction.md`. Preserve the spoken language.
7. **Finish to one video** (the "Parcel Manager" style — captions + fitted/ducked
   music + SFX + animated overlays): `gen-sounds --fit`, build the Remotion
   overlays, then `produce finalize` -> `output/*.FINAL.mp4` + double-click
   launchers. The full recipe and knobs are in **docs/FINISHING-PATTERN.md**.
8. **Hand-tweak in DaVinci Resolve** (optional): open `output/my-video.*.fcpxml`
   (`File > Import > Timeline`); captions stay editable. See docs/DAVINCI.md.
   Share `previews/*.captioned.mp4` for quick review. Status any time:
   `uv run produce info my-video`.

## Planned
8. Ask AI for an editing plan -> `edits/editing-plan.json` (review before applying).
9. Apply animated captions (Remotion) / motion graphics + branding.
10. Preview in Remotion Studio.
11. One-shot render of the final MP4 (`render --format shorts`).
12. QA, then publish manually.

## Golden rules
- Never overwrite source media.
- Never upload private recordings to external services without permission.
- AI suggestions are proposals — a human approves every cut.

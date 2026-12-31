# Production SOP

Standard operating procedure for producing one video. A teammate should be able
to follow this without writing code. (Stages 8+ arrive in later phases.)

## Available now
1. **Record** your footage.
2. **Create the project**
   ```
   uv run produce init my-video --brand topmap --format shorts
   ```
   Or scaffold from a reusable template (brand + style + structure in one go):
   ```
   uv run produce new my-video --template product-intro
   ```
   Templates: `product-intro`, `montage`, `voiceover`, `talking-head`
   (see `templates/README.md`). `new` also writes `edits/structure.json` — the
   segment outline to fill.
3. **Add the recording** to `workspace/projects/my-video/raw/`
   (or `uv run produce add my-video /path/to/file.mp4`).
4. *(optional)* Add music to `assets/` — either drop your own licensed file, or
   run `uv run gen-sounds my-video` for a royalty-free set. Remotion plays the
   first audio file there as a low background track.
5. **Run the edit cut** — trims dead silence, transcribes, and stages the cut,
   captions, brand and overlays into the Remotion project:
   ```
   uv run produce edit my-video
   ```
   - Auto-detects language (never translates). Force with `--language en|tl|ceb`.
   - Faster: `--model base`. Better quality: `--model large-v3`.
   - Keep pauses: `--no-silence`. Limit to a window: `--seconds 120`.
6. **Review & correct** `transcripts/my-video.tight.json` and `.srt`.
   Use `prompts/transcript-correction.md`. Preserve the spoken language.
7. *(optional)* Add timed overlays in `edits/overlays.json`
   (`[{label, sub, start, duration}]`) — by hand or via the editing-plan skill.
8. **Preview live** in Remotion Studio and adjust the look:
   ```
   cd remotion && npm start      # pick the "StudioVideo" composition
   ```
9. **Render the final video**:
   ```
   uv run produce finalize my-video   # -> output/*.FINAL.mp4 + PLAY launcher
   ```
   The full recipe and knobs are in **docs/FINISHING-PATTERN.md**. Status any
   time: `uv run produce info my-video`.

## Planned
- Ask AI for an editing plan -> `edits/editing-plan.json` + `overlays.json`.
- Richer motion-graphics components (icons, transitions, animated numbers).
- One-shot render across brands/formats.
- QA, then publish manually.

## Golden rules
- Never overwrite source media.
- Never upload private recordings to external services without permission.
- AI suggestions are proposals — a human approves every cut.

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
4. *(optional)* Drop whoosh/pop sounds into
   `workspace/projects/my-video/assets/sfx/` to seed an accent track.
5. **Run the edit cut** — trims dead silence, transcribes, burns an animated
   caption preview, and builds the Kdenlive project:
   ```
   uv run produce edit my-video
   ```
   - Auto-detects language. Force with `--language en|tl|ceb`.
   - Faster: `--model base`. Better quality: `--model large-v3`.
   - Keep pauses: `--no-silence`. Limit to a window: `--seconds 120`.
6. **Review & correct** `transcripts/my-video.tight.json` and `.srt`.
   Use `prompts/transcript-correction.md`. Preserve the spoken language.
7. **Final edit in Kdenlive**: open `output/my-video.tight.kdenlive`, adjust
   captions/animations/SFX, then export. Share `previews/*.captioned.mp4` for
   quick review. Check status any time: `uv run produce info my-video`.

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

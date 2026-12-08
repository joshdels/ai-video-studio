# Roadmap & progress

Build incrementally. One phase at a time; test and document each before moving on.

## ✅ Phase 1 — Foundation, transcription & edit cut (done)
- [x] Inspect environment & dependencies
- [x] Repository structure + isolated project workspaces
- [x] uv package (`pyproject.toml`), config-driven (`[tool.videostudio]` + env)
- [x] FFmpeg audio extraction (`extract_audio.py`)
- [x] Dead-silence trimming (`silence.py`, FFmpeg silencedetect)
- [x] Pluggable multilingual transcription (`transcribe.py`, faster-whisper)
- [x] JSON / TXT / SRT / word-caption outputs (`generate_subtitles.py`)
- [x] Animated ASS caption preview (`burn_captions.py`)
- [x] Kdenlive project export (`kdenlive.py`, generated via `melt` = valid MLT)
- [x] CLI: `init`, `add`, `transcribe`, `edit`, `demo`, `info`
- [x] Brand presets, AI prompts, Claude skills, docs, tests
- [ ] Test on real English/Tagalog/Bisaya recordings & record accuracy
- [x] Generate `.kdenlive` via `melt` so it opens cleanly (validated by re-parse)

## ⬜ Phase 2 — Animated captions (Remotion)
- [ ] Initialize Remotion, basic composition
- [ ] Load `captions.json`; Shorts-style word-by-word captions
- [ ] Preview + render first vertical MP4

## ⬜ Phase 3 — Motion graphics
- [ ] HookText, LowerThird, KeywordHighlight, AnimatedNumber, Transition, Outro

## ⬜ Phase 4 — AI editorial assistance
- [ ] `editing-plan.json` schema + reviewable proposals (see editing-plan skill)
- [ ] Approved cuts + caption re-sync

## ⬜ Phase 5 — Automation & docs
- [ ] Unified `prepare` / `render --brand --format` CLI
- [ ] Branding application, validation, error handling
- [ ] Reusable production templates

## Known limitations
- Python 3.12 is recommended for faster-whisper; newer versions may lack
  prebuilt ctranslate2 wheels (see SETUP).
- Cebuano/Bisaya recognition is best-effort and needs human review.
- The `.kdenlive` export needs `melt` (ships with Kdenlive) for music tracks;
  without it, only a basic video-only project is written.

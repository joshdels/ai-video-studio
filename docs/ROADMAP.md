# Roadmap & progress

Build incrementally. One phase at a time; test and document each before moving on.

> **The finishing recipe** (captions + fitted/ducked music + SFX + animated
> Remotion overlays → one double-clickable `FINAL.mp4`) is documented in
> **[docs/FINISHING-PATTERN.md](FINISHING-PATTERN.md)** — follow it for every
> new walkthrough video.

## ✅ Phase 1 — Foundation, transcription & edit cut (done)
- [x] Inspect environment & dependencies
- [x] Repository structure + isolated project workspaces
- [x] uv package (`pyproject.toml`), config-driven (`[tool.videostudio]` + env)
- [x] FFmpeg audio extraction (`extract_audio.py`)
- [x] Dead-silence trimming (`silence.py`, FFmpeg silencedetect)
- [x] Pluggable multilingual transcription (`transcribe.py`, faster-whisper)
- [x] JSON / TXT / SRT / word-caption outputs (`generate_subtitles.py`)
- [x] Animated ASS caption preview (`burn_captions.py`)
- [x] DaVinci Resolve project export (`davinci.py`, FCPXML — opens directly,
      captions as an editable subtitle track, music/SFX on audio lanes)
- [x] Live DaVinci control + conversational MCP server (`resolve.py`,
      `resolve_mcp.py`, `.mcp.json`) — see docs/DAVINCI.md
- [x] Royalty-free music/SFX synthesis (`soundgen.py`, `gen-sounds`)
- [x] CLI: `init`, `add`, `transcribe`, `edit`, `demo`, `info`, `resolve`
- [x] Brand presets, AI prompts, Claude skills, docs, tests
- [ ] Test on real English/Tagalog/Bisaya recordings & record accuracy
- [x] FCPXML validated by re-parse; opens in Resolve via Import > Timeline
- [~] Kdenlive export **removed** — DaVinci Resolve is the single edit surface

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
- Live DaVinci scripting needs Resolve running with "External scripting using =
  Local"; otherwise use the `.fcpxml` (`produce resolve <p> --file`), which
  needs no scripting.
- Resolve's API can't reliably script Text+ titles or ripple trims, so those
  stay manual; on-screen text ships as an editable subtitle track.

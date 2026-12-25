# Roadmap & progress

Build incrementally. One phase at a time; test and document each before moving on.

> **The finishing recipe** (brand captions + low music + animated Remotion
> overlays → one double-clickable `FINAL.mp4`) is documented in
> **[docs/FINISHING-PATTERN.md](FINISHING-PATTERN.md)** — follow it for every
> new walkthrough video.

## ✅ Phase 1 — Foundation, transcription & edit cut (done)
- [x] Repository structure + isolated project workspaces
- [x] uv package (`pyproject.toml`), config-driven (`[tool.videostudio]` + env)
- [x] FFmpeg audio extraction (`extract_audio.py`)
- [x] Dead-silence trimming (`silence.py`, FFmpeg silencedetect)
- [x] Pluggable multilingual transcription (`transcribe.py`, faster-whisper,
      auto-detects language, never translates)
- [x] SRT + word-level caption outputs (`generate_subtitles.py`)
- [x] Royalty-free music/SFX synthesis (`soundgen.py`, `gen-sounds`)
- [x] Brand presets, AI prompts, Claude skills, docs, tests
- [ ] Test on real English/Tagalog/Bisaya recordings & record accuracy

## ✅ Phase 2 — Remotion as the edit/render surface (done)
- [x] `StudioVideo` composition composites the cut + captions + overlays + brand
      cards + music (`remotion/src/`)
- [x] `studio.py` stages the cut into `remotion/public/` and props into
      `remotion/props/<name>.json`; `calculateMetadata` matches each recording
- [x] Word-by-word captions styled by the brand preset (`Captions.tsx`)
- [x] `finalize` drives `npx remotion render` → `output/*.FINAL.mp4` + launcher
- [x] CLI: `init`, `add`, `transcribe`, `edit`, `finalize`, `demo`, `info`
- [x] DaVinci Resolve + Kdenlive **removed** — Remotion is the single surface

## ⬜ Phase 3 — Richer motion graphics
- [x] In-Studio visual controls via a Zod **schema** (`remotion/src/types.ts`):
      sliders/dropdowns for caption position/size/color/nudge, overlay placement,
      music volume, brand-cards toggle — see `docs/REMOTION.md`
- [ ] Icon components (from a popular library, e.g. lucide/iconify) usable in overlays
- [ ] HookText, KeywordHighlight, AnimatedNumber, Transition, animated Outro
- [ ] Brand intro/outro video stingers (not just text cards)

## ⬜ Phase 4 — AI editorial assistance
- [ ] `editing-plan.json` schema + reviewable proposals (see editing-plan skill)
- [ ] AI generates `overlays.json` (labels, timing, suggested icons) from the
      transcript + a brand/style brief — human approves before render

## ⬜ Phase 5 — One-shot + deploy
- [ ] Unified `prepare` / one-shot render across brands/formats
- [ ] Render presets per format (shorts/landscape/square/portrait)
- [ ] A "run → render → deploy" path (publish the FINAL to its destination)

## Vision
Prompt the AI with the topic → it applies **your brand standards** (colors,
type, logo, captions) → it generates the Remotion **text + icons/drawings** from
popular component libraries → assembles them in the Remotion **StudioVideo**
composition → **render & deploy**. Phases 3–5 build toward this; the Remotion
surface and props contract (Phase 2) are the foundation.

## Known limitations
- Python 3.12 is recommended for faster-whisper; newer versions may lack
  prebuilt ctranslate2 wheels (see SETUP).
- Node.js is required for Remotion (`npm install` in `remotion/`).
- Cebuano/Bisaya recognition is best-effort and needs human review.
- Background music plays at a constant low volume (no sidechain ducking yet);
  for heavy music, mix the bed yourself before dropping it in `assets/`.

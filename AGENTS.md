# AGENTS.md — guidance for AI assistants working in this repo

This is an **internal marketing production system**, not a commercial product.
Prioritize a working video over sophisticated architecture.

## Do
- Keep it local-first. KISS, DRY, separation of concerns.
- Use `pathlib`; handle Windows paths with spaces (repo lives in `D:\1. PROJECT\`).
- Preserve the speaker's original language — never auto-translate.
- Treat source media as immutable; always write to new paths.
- Build incrementally, one phase at a time. Test each stage and report limits.
- Route transcription through the `TranscriptionEngine` interface in
  `src/videostudio/transcribe.py` so models stay swappable.
- The code is a uv package under `src/videostudio/`; run it with `uv run
  produce ...`. Add deps to `pyproject.toml` (`uv add`), never a requirements file.
- Don't hard-code paths, folder names, extensions or defaults: read them from
  `videostudio.config.CONFIG` (`[tool.videostudio]` + `VIDEOSTUDIO_*` env).

## Don't build
A SaaS platform, database, auth, FastAPI backend, custom web dashboard, or a
complex visual editor. Remotion Studio is the preview/edit surface — don't add
another editor or re-introduce DaVinci Resolve / Kdenlive.

## Privacy
Never upload private recordings or transcripts to external services without the
user's explicit permission. Never commit raw media, outputs, models, or secrets.

## Current status
Working: `init`, `add`, `transcribe`, `edit`, `finalize`, `demo`, `info`,
`gen-sounds`. **Remotion is the single edit/render surface** (DaVinci Resolve and
Kdenlive support were removed). The pipeline keeps the local tool stack —
**faster-whisper** (transcription, auto-detects language, never translates) and
**FFmpeg** (audio extract, trim, silence cut) — and ends in Remotion:

- `edit <p>` trims dead silence → transcribes → generates `.srt` + word-level
  `.captions.json` → **stages the cut, captions, brand preset and any overlays
  into the Remotion project** (`src/videostudio/studio.py`): media is copied
  into `remotion/public/<p>/`, everything else into `remotion/props/<p>.json`.
- Preview live in **Remotion Studio** (`cd remotion && npx remotion studio
  src/index.ts --props=props/<p>.json`, composition `StudioVideo`). The
  composition has a Zod **schema** (`remotion/src/types.ts`), so Studio's props
  panel (Ctrl/Cmd+J) gives sliders/dropdowns for caption position/size/color,
  overlay placement, music volume and brand cards — see `docs/REMOTION.md`.
- `finalize <p>` drives `npx remotion render` on `StudioVideo` → one
  double-clickable `output/<base>.FINAL.mp4` (+ a `.cmd` launcher).

`StudioVideo` (`remotion/src/StudioVideo.tsx`) composites, in order: the cut
recording, optional low background music, brand-styled word captions
(`Captions.tsx`), timed lower-thirds (`Overlay.tsx`, fed by an optional
`edits/overlays.json`), and optional brand title/CTA cards. Props shapes are in
`remotion/src/types.ts`. `gen-sounds <p>` synthesizes royalty-free music + SFX
into `assets/` (we never ship licensed audio). Brand tone: deep green `#0B6E4F`
+ amber `#F4A300`, driven by `brands/<brand>.json`. **Many videos share ONE
Remotion project** — one `StudioVideo` composition, a props file per video; never
duplicate the `remotion/` folder. **The finishing recipe is
`docs/FINISHING-PATTERN.md`** and the how-to is **`docs/REMOTION.md`**; see also
`remotion/README.md`. AI-generated
overlays/icons and a one-shot renderer are planned (`docs/ROADMAP.md`,
`docs/ARCHITECTURE.md`). The project-operator workflow lives in Claude skills
under `.claude/skills/` — see `.claude/skills/README.md`.

## Creative layer
A video is **brand** (`brands/`, who it's for) × **style** (`styles/`, how it
looks & moves) × **format** (aspect ratio) × **banks** (`banks/`, local asset
dictionaries the AI scans). Styles are motion/direction presets
(`styles/STYLE.md`; load with `common.load_style`). Banks are committed JSON
dictionaries — `banks/broll`, `banks/sfx`, `banks/icons` (Lucide names + Esri
Calcite + an offline SVG fallback; packs in `banks/icons/vendor/` are
git-ignored) — loaded with `common.load_bank`; see `banks/README.md`. Reusable
`templates/` (brand+style+structure) are planned. Alongside the operator skills
there are **director skills** — `style-direction`, `apple-design`, `slides`,
`montage`, `voiceover` — that shape the look and structure. External generators
(AI images, Google image references, cloud voiceover) stay **opt-in behind
swappable engines**, keyed and off by default — local-first still holds.

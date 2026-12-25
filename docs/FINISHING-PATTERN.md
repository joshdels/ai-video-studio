# Finishing pattern — the "Parcel Manager" style

The repeatable recipe for a polished walkthrough: a screen recording with
**brand captions, low background music, and animated informational text
overlays**, composited entirely in **Remotion** and rendered to one
double-clickable file. Follow this for every new walkthrough video.

Tone: **calm, informational, branded** (TopMap deep green `#0B6E4F` + amber
highlight `#F4A300`). Preserve the speaker's language — never translate.

## The commands

```bash
# 0. create + add the recording (once)
uv run produce init <name> --brand topmap --format landscape
uv run produce add <name>  path\to\recording.mp4

# 1. the cut: trim silence -> transcribe -> stage into Remotion
uv run produce edit <name>

# 2. (optional) royalty-free music + SFX (synthesized, never licensed)
uv run gen-sounds <name>

# 3. preview live, adjust, then render
cd remotion && npm install     # first time only
npm start                      # Remotion Studio -> "StudioVideo"
cd ..
uv run produce finalize <name> # -> output/*.FINAL.mp4 + PLAY launcher
```

Output lands in `workspace/projects/<name>/output/`:
- `*.FINAL.mp4` — the finished video (watch this)
- `PLAY final video.cmd` — double-click to play

## What each layer does (and where to tune it)

Everything is one Remotion composition, `StudioVideo`
(`remotion/src/StudioVideo.tsx`), driven by `remotion/props/<name>.json` that
`produce edit` stages. Tune the look two ways, no re-cut needed:

- **Live in Studio** (fastest): press **Ctrl/Cmd + J** for the props panel —
  sliders/dropdowns for caption position, size, color, nudge, overlay placement,
  music volume, and a brand-cards toggle. See [REMOTION.md](REMOTION.md).
- **In code** (`remotion/src/`) for anything deeper; Studio hot-reloads on save.

### Captions — `remotion/src/Captions.tsx`
Bold, lower on screen, with the active word in the brand's amber. All knobs come
from `brands/<brand>.json` → `captions`: `wordsPerCaption`, `activeWordColor`,
`fontSize`, `position`, `outline`, `shadow`. The text is the verbatim transcript
(`transcripts/<name>.captions.json`) — review it before rendering; never
translate.

### Music — `src/videostudio/soundgen.py`
`gen-sounds <name>` writes a royalty-free bed into `assets/`. `studio.py` picks
the first audio file in `assets/` and Remotion plays it as a low background
track (`musicVolume`, default `0.12`) under the original voice. Drop a licensed
bed into `assets/` to use your own.

### Overlays — `remotion/src/Overlay.tsx`
Informational lower-thirds (amber accent on a dark brand card), shown at timed
section points. Provide them in `workspace/projects/<name>/edits/overlays.json`:

```json
[
  { "label": "Configure to CAD", "sub": "Accept Central Hub data", "start": 9.0, "duration": 4 }
]
```

The editing-plan skill can generate this file from the transcript. Style lives
in `Overlay.tsx`.

### Brand cards — `remotion/src/StudioVideo.tsx`
An optional title card (the brand `name`) opens the video and a CTA card (the
brand `cta`) closes it. Both come straight from `brands/<brand>.json`.

## Checklist for the next video
1. `produce edit`, then **review the transcript** (don't translate).
2. `gen-sounds` (or drop a licensed bed in `assets/`).
3. Write `edits/overlays.json` copy + times for the new content.
4. `cd remotion && npm start` — preview `StudioVideo`, adjust styles.
5. `produce finalize`; replay the FINAL.

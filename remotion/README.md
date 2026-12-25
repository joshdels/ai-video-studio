# Remotion — the edit & render surface

Remotion is where the video is actually composited and rendered. The Python
pipeline (`uv run produce edit <project>`) stages everything into this project;
Remotion turns it into the finished video.

## What gets composited

One composition, **`StudioVideo`** (`src/StudioVideo.tsx`), layers:

1. the cut recording (`OffthreadVideo`, keeps the original voice);
2. optional low background music (first audio file in the project's `assets/`);
3. word-level **captions** styled by the brand preset (`src/Captions.tsx`);
4. timed informational **lower-thirds / overlays** (`src/Overlay.tsx`);
5. an optional brand **title card** (in) and **CTA card** (out).

Everything is driven by props the Python side writes to
`props/<project>.json`, with media copied into `public/<project>/`. Dimensions,
fps and duration are read from those props via `calculateMetadata`, so the
composition matches each recording automatically.

## Use

```bash
cd remotion
npm install            # one-time (Remotion + zod schema controls)

# after `uv run produce edit <project>` has staged the project:
npx remotion studio src/index.ts --props=props/<project>.json
#   -> http://localhost:3000 — pick StudioVideo, preview live
```

`npm start` works too but loads the empty sample; pass `--props` to preview a
real project.

### Live controls (Ctrl/Cmd + J)

`StudioVideo` has a Zod **schema** (`src/types.ts`), so Studio's props panel is a
real form: dropdowns and sliders for caption position / size / color / nudge,
overlay placement, music volume, and a brand-cards toggle. Drag them and the
preview updates live; values save into `props/<project>.json`. Full walkthrough:
[`docs/REMOTION.md`](../docs/REMOTION.md).

Then render from the repo root (drives `npx remotion render` for you and drops
the final in the project's `output/`):

```bash
uv run produce finalize <project>
```

To render directly here instead:

```bash
npx remotion render src/index.ts StudioVideo out.mp4 --props=props/<project>.json
```

## Editing the look

- **Captions** — `src/Captions.tsx`. Grouping, colors, size and position all
  come from the brand preset's `captions` block (`brands/<brand>.json`).
- **Overlays** — add an `edits/overlays.json` to the project
  (`[{ "label", "sub", "start", "duration" }]`); the editing-plan skill writes
  these. Style lives in `src/Overlay.tsx`.
- **Brand cards** — `src/StudioVideo.tsx` (`CardText`). Title uses the brand
  `name`, the outro uses the brand `cta`.

Props shapes are typed in `src/types.ts`.

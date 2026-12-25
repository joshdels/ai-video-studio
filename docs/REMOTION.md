# Using Remotion — the edit & render surface

Remotion is where your video is composited, previewed, and rendered. This is the
day-to-day "how do I actually use it" guide. For the finishing recipe (music,
overlays, brand tone) see [FINISHING-PATTERN.md](FINISHING-PATTERN.md); for the
command reference see the main [README](../README.md).

> **Key idea:** Remotion is **video as code**, not a drag-and-drop editor. The
> layout is defined once in `remotion/src/`, and each video is just a different
> set of **props** (its cut + captions + brand + overlays). You tweak the look
> with **sliders and dropdowns** in Studio — not by dragging clips around.

---

## 1. The one-time setup

```bash
cd remotion
npm install        # installs Remotion + the schema controls (zod)
```

You also need [Node.js](https://nodejs.org/) on your PATH. The first render
downloads a headless Chromium (cached afterwards).

## 2. The everyday workflow

```bash
# 1. cut + transcribe + stage the recording into Remotion
uv run produce edit <project>

# 2. preview & adjust the look live
cd remotion
npx remotion studio src/index.ts --props=props/<project>.json
#   -> opens http://localhost:3000 ; pick the "StudioVideo" composition

# 3. render the finished video
uv run produce finalize <project>
#   -> workspace/projects/<project>/output/<cut>.FINAL.mp4  (+ PLAY launcher)
```

`npm start` also works for step 2, but it loads the empty sample. Pass
`--props=props/<project>.json` to preview a real staged project.

## 3. Editing the look in Studio (no code)

In Studio, open the **props panel**: press **Ctrl/Cmd + J**, or click the panel
icon at the top-right. Because the `StudioVideo` composition has a **schema**,
that panel is a real form with these controls:

| Control | What it does |
|---|---|
| **captionPosition** | caption block at `top` / `center` / `bottom` |
| **captionFontSize** | caption size (slider) — leave unchecked to use the brand default |
| **captionActiveColor** | highlight color of the spoken word (color picker) |
| **captionNudge** | how far the captions sit from the edge (% slider) |
| **overlayPosition** | the lower-third card: `bottom-left` / `bottom-center` / `top-left` / `top-center` |
| **musicVolume** | background-music level (0–1 slider) |
| **showBrandCards** | toggle the brand title / CTA cards on or off |

Drag a slider or change a dropdown and the preview updates **live**. These
override the brand preset and are saved in that project's
`props/<project>.json`. Fields left "undefined" fall back to the brand.

> Tip: don't put the captions **and** the overlay card at the top at the same
> time — they'll overlap. Keep one up, one down.

Deeper changes (new caption style, different overlay design, animations) are
code, in `remotion/src/` — Studio hot-reloads the moment you save:

- `StudioVideo.tsx` — the overall layout (video + music + captions + overlays + cards)
- `Captions.tsx` — caption look and grouping
- `Overlay.tsx` — the lower-third card
- `types.ts` — the props + the Studio **schema** (add a control here)

## 4. Overlays (the section cards)

Overlays come from an optional `edits/overlays.json` in the project:

```json
[
  { "label": "Configure to CAD", "sub": "Accept Central Hub data", "start": 9.0, "duration": 4 }
]
```

`start`/`duration` are seconds. Add, remove, or retime them here, then re-preview
or re-render. The editing-plan skill can generate this file from the transcript.

## 5. Many videos → ONE Remotion project

Do **not** copy the `remotion/` folder per video. The project is a reusable
template; each video is a separate props file. This keeps one style pattern for
all of them (DRY):

```
remotion/
  src/StudioVideo.tsx          one composition = the shared style pattern
  props/videoA.json            video A's cut + settings
  props/videoB.json            video B's cut + settings
  public/videoA/ public/videoB/   each video's staged media
brands/topmap.json             the shared brand, used by every video
```

- Fix the caption style or brand **once** and every video inherits it.
- Per-video differences (caption at top for A, bottom for B) live in each
  video's own props file, set with the Studio sliders.
- Preview a specific one: `npx remotion studio src/index.ts --props=props/<name>.json`.
- Render a specific one: `uv run produce finalize <name>`.

Duplicate the Remotion project only if a video needs a fundamentally different
composition — which videos sharing your brand never do.

## 6. Rendering notes

- `produce finalize` renders at the staged `width`/`height`/`fps` (probed from
  the cut). For a long recording, a 1080p/30fps render is a good balance; 720p
  renders roughly twice as fast again.
- Render time scales with frame count: `duration × fps`. A ~4-minute 1080p clip
  is thousands of frames and takes a while on CPU — expect minutes, not seconds.
- To render a quick preview, cap the length by lowering `durationInFrames` in
  the props file (e.g. `120 × fps` for a 2-minute cut).

## 7. Troubleshooting

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for the common ones (npx not found,
captions missing, wrong size). Quick hits:

- **Preview looks black** — the recording at that moment is just dark; scrub a
  few seconds. The video is the full-frame background.
- **Studio panel is bare JSON, no sliders** — Studio didn't load the schema;
  restart it (`npx remotion studio …`) and refresh the browser.
- **Changed props but Studio didn't update** — refresh the browser tab (F5);
  Studio re-reads `--props` on reload. Code changes hot-reload without a refresh.

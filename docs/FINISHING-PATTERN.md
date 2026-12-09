# Finishing pattern — the "Parcel Manager" style

The repeatable recipe that produced `parcel_manager.FINAL.mp4`: a screen-recording
walkthrough with **brand captions, fitted + ducked music, small SFX, and animated
informational text overlays**, ending in one double-clickable file (and a DaVinci
project you can still open). Follow this for every new walkthrough video.

Tone: **calm, informational, branded** (TopMap deep green `#0B6E4F` + amber
highlight `#F4A300`). Preserve the speaker's language — never translate.

## The 5 commands

```bash
# 0. create + add the recording (once)
uv run produce init <name> --brand topmap --format landscape
uv run produce add <name>  path\to\recording.mp4

# 1. the cut: trim silence -> transcribe -> captions -> DaVinci .fcpxml
uv run produce edit <name>

# 2. royalty-free music fitted to the cut + SFX set (synthesized, never licensed)
uv run gen-sounds <name> --fit

# 3. animated informational overlays (edit copy/timing first — see below)
cd remotion && npm install   # first time only
npm run build                # renders out/*.mov (ALPHA) + out/manifest.json
cd ..

# 4. composite EVERYTHING into one double-clickable final + launchers
uv run produce finalize <name>
```

Output lands in `workspace/projects/<name>/output/`:
- `*.FINAL.mp4` — the finished video (watch this)
- `PLAY final video.cmd` — double-click to play
- `Open in DaVinci.cmd` + `*.fcpxml` — editable DaVinci timeline (captions as an
  editable subtitle track; see `docs/DAVINCI.md`)

## What each layer does (and where to tune it)

### Captions — `src/videostudio/burn_captions.py`
Bold, **lower on screen**, inside a **translucent box** so they read over white app
UIs, with **brand keywords in amber**. Knobs (via `brands/topmap.json` → `captions`):
`marginBottom` (0.06 = low), `box`/`boxColour` (readability box), `fontSize`,
`activeWordColor` (keyword highlight). Brand keywords live in `_KEYWORDS` in that
file — add product terms there so they auto-highlight.

### Music — `src/videostudio/soundgen.py` + the finalize mix
`gen-sounds <name> --fit` writes a `calm-corporate-bed.wav` **matched to the cut's
length**. It's then **ducked under the voice** (ffmpeg sidechain) so speech stays
clear. Swap in your own licensed bed by dropping a file in `assets/music/`.

### SFX — `assets/sfx/*.wav`
Small synthesized hits (whoosh/pop/click/ding/transition). The finalize mix drops a
subtle one at each overlay start time. Keep them quiet — they punctuate, not distract.

### Animated overlays — `remotion/`
Informational lower-thirds (amber accent on dark brand card), composited **on top**
of the video at timed section points. Edit **copy + start times** in
`remotion/render-overlays.mjs` (the `overlays` array), then `npm run build`.
Component + styling: `remotion/src/Overlay.tsx`; register new comps in `Root.tsx`.

> **Transparency gotcha (important):** Remotion's `vp8`/`prores` video encoders
> dropped the alpha channel here, which painted a black box over the whole frame.
> The fix (already wired into `render-overlays.mjs`): render a **PNG sequence**
> (`--sequence --image-format=png`) and let ffmpeg pack it into a **ProRes 4444 mov
> with `yuva444p10le`**. Verify any new overlay composites over a solid color before
> trusting it:
> ```
> ffmpeg -y -f lavfi -i color=red:s=854x480:d=1 -ss 2 -i remotion/out/<id>.mov \
>   -filter_complex "[1:v]scale=854:480[o];[0:v][o]overlay=format=auto" -frames:v 1 check.png
> ```

### Composite — `src/videostudio/finalize.py`
Lays the overlays onto the music+caption video (`overlay=format=auto` uses the alpha),
copies the mixed audio, writes `*.FINAL.mp4` and the `.cmd` launchers. Re-run it any
time after changing overlays, captions, or audio.

## Checklist for the next video
1. `produce edit`, then **review the transcript** (don't translate).
2. `gen-sounds --fit` (or drop a licensed bed in `assets/music/`).
3. Rewrite `remotion/render-overlays.mjs` copy + times for the new content; add the
   new product terms to `_KEYWORDS`; `npm run build`.
4. `produce finalize`; spot-check a frame per overlay; replay the FINAL.
5. For hand tweaks, open the `.fcpxml` in DaVinci (captions stay editable).

# Remotion — animated informational text overlays

Branded lower-thirds for the walkthroughs (Parcel Manager tone: calm, informational,
deep-green + cream). Rendered as **transparent** `.webm` clips and composited onto
the cut by the Python side (`uv run produce finalize <project>`).

## Use
```
cd remotion
npm install              # one-time
npm run build            # renders overlays -> out/*.webm + out/manifest.json
```
Then from the repo root:
```
uv run produce finalize <project>   # lays the overlays onto music+captions -> FINAL.mp4
```

## Edit the text / timing
`render-overlays.mjs` holds the list of overlays (label, sub, start time in
seconds, mapped to the spoken sections). Change the copy or timings there and
re-run `npm run build`. Component + style live in `src/Overlay.tsx`; register new
compositions in `src/Root.tsx`.

Preview interactively with `npm start` (Remotion Studio).

Planned additions: HookText, KeywordHighlight, AnimatedNumber, Transition, Outro.

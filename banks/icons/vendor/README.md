# Icon vendor packs (git-ignored)

Full third-party icon packs live here. The SVGs themselves are **git-ignored**
(only this README is committed) — the dictionary at `../icons.json` and the small
offline fallback set at `../svg/` are what's version-controlled.

Currently populated:

- **`lucide/`** — Lucide icons (ISC licensed, free for commercial use). Stroke
  `currentColor`, 24×24, so brand/style colours apply. This is the primary set
  (`icons.json` maps names to Lucide, rendered in Remotion via `lucide-react`).

## Re-download / add more

```bash
# from repo root — grab a Lucide icon into the vendor pack
curl -fsSL -o "banks/icons/vendor/lucide/<name>.svg" \
  "https://unpkg.com/lucide-static@latest/icons/<name>.svg"
```

Names: https://lucide.dev/icons/ · Esri Calcite:
https://developers.arcgis.com/calcite-design-system/icons/ · FontAwesome:
https://fontawesome.com/icons

After downloading, add a row to `../icons.json` so the AI can find it.

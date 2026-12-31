---
name: style-direction
description: Choose or define the motion/direction style for a video (how it looks and moves) and write the creative brief. Use when the user asks for a "style", "look", "vibe", "direction", "animation feel", or wants to pick/create a styles/<style>.json preset. Phase 3 — the direction layer.
---

# Style direction

Decide **how a video looks and moves** — separate from brand (colours/type/logo)
and format (aspect ratio). You pick one of the presets in `styles/` or define a
new one, then write a short brief the other skills follow.

## Orient
- Read `styles/STYLE.md` for the schema, then the presets: `styles/clean.json`,
  `styles/kinetic.json`, `styles/montage.json`.
- The video's `project.json` already names a `brand`; styles are chosen the same
  way. Default style is `[tool.videostudio.defaults].style` in `pyproject.toml`.

## Do
1. Ask (or infer) the goal: product intro, montage, talking-head, explainer,
   short-form hook? And where it plays (shorts/landscape/…).
2. **Recommend one preset** and say why in one or two sentences. Map it to a
   director skill: `clean` → apple-design, `kinetic` → slides, `montage` →
   montage.
3. If none fit, **create `styles/<id>.json`** by copying the closest preset and
   editing `direction`, `pacing`, `motion`, `broll`, `music`, `captions`. Keep
   unknown keys you add — the schema is passthrough-friendly.
4. Produce a 3–5 line **creative brief**: the one-paragraph direction, pacing,
   caption/overlay motion, b-roll density, music mood.

## Rules
- Style is a *proposal* for the look; the human confirms before rendering.
- Don't invent brand colours here — those come from `brands/<brand>.json`.
- Styles currently drive the **brief and the other skills**; the live Remotion
  render still reads the brand preset (motion-field wiring is a later increment).
- Keep it local; no external calls to choose a style.

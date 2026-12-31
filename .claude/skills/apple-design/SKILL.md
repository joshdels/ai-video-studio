---
name: apple-design
description: Apply clean, premium, Apple-style design principles to a video's look — restraint, hierarchy, generous space, calm motion. Use when the user wants an "Apple" / minimal / premium / high-end feel, or asks to make a video look more polished and less busy. Phase 3 — a design lens over the other skills.
---

# Apple-style design

A **design lens**, not a separate pipeline. It tightens whatever the slides,
montage, and caption work produce toward a calm, premium result. Pairs with
`styles/clean.json`.

## Principles
- **Restraint.** One idea on screen at a time. If in doubt, remove it.
- **Hierarchy.** One clear focal point per frame; everything else recedes.
- **Space.** Generous margins and negative space; let content breathe. Don't
  fill the frame edge to edge.
- **Type.** A tight type scale, real line-height, few weights. Large, confident
  headlines; quiet body. Use the brand's `typography`.
- **Colour.** Mostly neutral; brand colour as a single deliberate accent, not
  everywhere. Honour the brand `colors`.
- **Motion.** Slow, eased, purposeful (fades, gentle scale). Nothing bounces,
  spins, or flies. Transitions are soft cuts or fades.
- **Captions.** Understated — support, not spectacle. Smaller size, clean
  position, no heavy outlines unless legibility needs them.

## Do
1. Review the proposed slides/overlays/captions against the principles above and
   **cut what's decorative**.
2. Prefer `styles/clean.json`; nudge `fontScale` down, `cutsPerMinute` down,
   transitions to `fade`.
3. Suggest specific trims: fewer words, more space, one accent colour, slower
   entrances.
4. Keep line icons (Lucide, `line` style) over solid; one per idea at most.

## Rules
- This lens never overrides brand identity — it applies it with discipline.
- Still a proposal; the human approves. Keep it local.

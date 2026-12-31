---
name: slides
description: Design slide-style / kinetic-typography segments for a video (title cards, big-text points, stat reveals, section breaks) rendered in Remotion. Use when the user wants slides, text animations, bullet reveals, lower-thirds sequences, or a "frontend-slides" look. Phase 3.
---

# Slides (kinetic typography)

Design the **text-driven segments** of a video — title cards, one-big-idea
points, animated stats, section breaks, the CTA — composited in Remotion. Think
"frontend slides": clean HTML/CSS/motion, one idea per frame, animated on entry.

## Orient
- Style sets the motion: read the chosen `styles/<style>.json` (`motion`,
  `pacing`). `kinetic` → bold pop/zoom; `clean` → quiet fades.
- Brand sets colour + type: `brands/<brand>.json` (`colors`, `typography`).
- Icons come from `banks/icons/icons.json` (Lucide names, rendered via
  `lucide-react`).
- Slides render through the one `StudioVideo` composition (`remotion/src/`) —
  **never** spin up a second Remotion project or editor (per AGENTS.md).

## Do
1. Turn the key points into a **slide list**: one idea per slide, with the
   on-screen text, an optional icon (by bank name), entry animation, and a
   duration that fits the pacing.
2. Keep text short — a headline + at most a short sub. Numbers animate (count-up)
   where the style is kinetic.
3. Propose where slides sit in the timeline relative to the cut / b-roll.
4. Implement as reusable, prop-driven pieces in `remotion/src/` (extend the
   existing components; add props to `remotion/src/types.ts` Zod schema so they
   show up in Studio's props panel). Build incrementally and preview in Studio.

## Rules
- One Remotion project, prop-driven; put knobs in the Zod schema.
- Respect brand type/colour and the style's motion — don't freestyle a new look.
- Keep copy in the speaker's language; never auto-translate.

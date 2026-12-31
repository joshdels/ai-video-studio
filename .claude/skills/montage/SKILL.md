---
name: montage
description: Build a promotional montage / advertisement — a cut that mixes AI-generated visuals and selected real footage, carried by music AND sound effects with real editing. Use for a promo, ad, sizzle/hype reel, product teaser, or any "make it feel like an ad, not just my screen recording" request. Multi-segment timeline, no continuous talking head. Phase 4 — proposals + production.
---

# Montage / Advertisement

A **promo ad**, not a narrated overview. The story is told by a **timeline of
short segments** cut to music, each one either an **AI-generated visual** (to
sell a concept) or a **slice of real footage** (to prove the product), with
**sound effects** on the cuts and sparse, punchy on-screen text.

> It should feel like an advertisement: hook → problem → product → proof →
> benefit → CTA. The viewer's own screen recording is *one ingredient*, used for
> the demo beats — not the whole video.

## The montage model (segment timeline)

A montage is an ordered list of **segments**, each:
`{ kind: "image" | "clip", src, start?, duration, label?, sub?, icon?, motion?, sfx? }`

- **`image`** — an AI-generated or stock visual (illustration / ad frame).
  Give it gentle motion (`motion: "kenburns"`) so a still feels alive.
- **`clip`** — a window of real footage (`src` + `start`/`duration` into the
  source). Pick the *best* few seconds that show a feature working.
- Each segment can carry a kinetic text `label`/`sub` + a bank `icon`, and an
  `sfx` accent (by bank id) on its entrance.

Segments are composited by the Remotion `StudioVideo` composition's segment
timeline (`segments` prop). Music is one bed under everything; SFX punctuate the
cuts. Brand intro/CTA cards bookend it.

## Do
1. **Write a storyboard**: 6–10 segments across the target length, labelled
   image vs clip, with the beat (hook/problem/product/proof/benefit/CTA), the
   on-screen line, the icon, and the SFX. Hand it back for approval.
2. **AI visuals** — for `image` segments, write tight prompts in the brand's
   look (see `styles/<style>.json` `direction` + brand colours) and generate
   them through the **image engine** (Canva is the connected provider). New
   assets only — never upload the user's private footage. Land them in the
   project's `assets/`.
3. **Real footage** — scrub the source for the moments that *show* each feature;
   record their `start`/`duration`. Keep windows short and active.
4. **Audio** — a music bed (`gen-sounds` or the user's track) + **SFX** on cuts
   and reveals, chosen by id from `banks/sfx/sfx.json`.
5. **Assemble** the `segments` prop, stage it, and preview in Remotion Studio.

## Rules
- Editorial output is a **proposal** — the human approves the storyboard, every
  clip window, and every AI prompt before generation/render.
- AI image generation is opt-in and keyed; confirm before sending prompts out.
- Never claim a clip/asset exists if it hasn't been generated or cut yet.
- Keep text minimal; let image + motion + sound lead. Preserve any real spoken
  language if a VO is present — never auto-translate.

# Styles — the direction layer

A **style** is the *motion and direction* preset for a video: how it's paced, how
captions and overlays animate, how often it cuts to b-roll, the music mood, the
icon look. It is the answer to **"how does this video move and feel?"** — kept
separate from **brand** (colours, type, logo — *who it's for*) and **format**
(aspect ratio — *where it plays*).

```
brand   = who it's for        (brands/<brand>.json)   colours, type, logo, CTA
style   = how it moves/feels   (styles/<style>.json)   pacing, motion, b-roll, music
format  = where it plays       shorts | landscape | square | portrait
```

One video picks **one of each**. The combination is what a **template** freezes
so the same design can carry different content (see `templates/`).

## Who reads a style

- **Director skills** (`montage`, `voiceover`, `slides`, `style-direction`,
  `apple-design`) read the style to make editorial decisions — shot length, when
  to cut to b-roll, caption animation, music mood.
- **Remotion** will consume the motion fields as props in a later increment
  (today they drive the *brief*; the brand preset still drives the live render).

## Schema

Every field is optional and free-form-friendly (unknown keys are preserved), so
you can grow it without touching code. Current fields:

| Field | Meaning |
|-------|---------|
| `id`, `name`, `description` | identity |
| `direction` | one paragraph of creative direction the AI should follow |
| `pacing.avgShotSeconds` | target length of a single shot/segment |
| `pacing.cutsPerMinute` | rough cut density |
| `pacing.energy` | `calm` \| `steady` \| `punchy` |
| `motion.captionAnimation` | `fade` \| `pop` \| `typewriter` \| `slide` |
| `motion.overlayAnimation` | `fade` \| `slide-up` \| `slide-in` \| `pop` |
| `motion.transition` | `cut` \| `fade` \| `slide` \| `zoom` |
| `motion.iconStyle` | `line` \| `solid` \| `duotone` (matches `banks/icons`) |
| `broll.density` | `none` \| `low` \| `medium` \| `high` |
| `broll.source` | `bank` \| `ai-generate` \| `mixed` |
| `music.mood` | e.g. `ambient`, `corporate`, `upbeat`, `cinematic` |
| `music.volume` | 0..1, background bed level |
| `captions.position` | `top` \| `center` \| `bottom` |
| `captions.fontScale` | multiplier on the brand caption size |
| `transcription.initialPrompt` | optional hint seeded to Whisper for this look |
| `notes` | anything else for a human/AI reading the preset |

## Presets shipped

- **clean** — calm, minimal, Apple-style restraint. Few cuts, gentle fades.
- **kinetic** — punchy social style. Fast cuts, pop captions, energetic music.
- **montage** — no talking head; b-roll cut to music with sparse text.

Add your own by copying a preset to `styles/<id>.json`.

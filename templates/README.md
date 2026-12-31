# Templates — reusable video recipes

A **template** freezes a design so the same look carries different content. It is
the combination the creative layer is built from:

```
template = brand  +  style  +  format  +  structure  +  banks  +  voiceover
           (who)    (how)     (where)    (segments)    (assets)  (narration)
```

Pick a template, give it new content, and you get an on-brand video without
re-deciding the design each time — e.g. every **TopMap** product intro looks the
same but says something different.

## Use

```
uv run produce new my-video --template product-intro
# overrides are allowed:
uv run produce new my-video --template montage --brand consulting --format shorts
```

`new` scaffolds the project workspace and writes `project.json` (brand, style,
format, voiceover method, the template id) plus `edits/structure.json` (the
segment outline to fill). From there the normal pipeline applies: drop media in
`raw/`, `produce edit`, review, `produce finalize`.

## Schema

| Field | Meaning |
|-------|---------|
| `id`, `name`, `description` | identity |
| `brand` | default brand preset (`brands/<brand>.json`) |
| `style` | default motion/direction preset (`styles/<style>.json`) |
| `format` | `shorts` \| `landscape` \| `square` \| `portrait` |
| `voiceover` | default narration method (`script` local, or gated `tts`/`clone`) |
| `banks` | which asset banks this template draws on |
| `structure[]` | ordered segments: `{ segment, seconds, notes }` |
| `skills` | director skills that suit this template |
| `music` | default `{ mood, volume }` |

Everything a template sets is a **default** — any field can be overridden on the
`produce new` command line. Copy a template to `templates/<id>.json` to add your
own.

## Shipped templates

- **product-intro** — clean, demo-led product introduction (hook → problem →
  solution → benefits → CTA). The TopMap product-intro recipe.
- **montage** — no talking head; b-roll cut to music with sparse text.
- **voiceover** — narration over b-roll + slides ("me talking over" / explainer).
- **talking-head** — to-camera piece with word captions (the classic cut).

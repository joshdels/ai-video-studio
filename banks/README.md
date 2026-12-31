# Banks — local asset dictionaries the AI scans

A **bank** is a local, version-controlled catalogue the AI reads to pick the
right asset for a cut. Each bank is a JSON "dictionary" of entries tagged with
*when to use* them, plus the folder of actual files. No network, no database —
just files and JSON, in the spirit of local-first, KISS.

```
banks/
  broll/   broll.json  + clips/   b-roll video the AI can cut away to
  sfx/     sfx.json     + audio/   sound effects (whoosh, click, ding, …)
  icons/   icons.json   + svg/     our small offline-fallback SVG set
                        + vendor/  downloaded packs (git-ignored)
```

Icons resolve to **Lucide** names first (rendered in Remotion via `lucide-react`),
with optional **Esri Calcite** names (handy for geospatial/mapping) and our own
`svg/` set as an offline fallback. Download full packs — Lucide, FontAwesome, or
Esri Calcite — into `banks/icons/vendor/`, which is **git-ignored**; only the
dictionary and the small `svg/` fallback are committed.

## How the AI uses a bank

1. Reads the `*.json` dictionary (small, always committed).
2. Matches the transcript/script keywords against each entry's `tags` and
   `when_to_use`.
3. Proposes which asset goes where (a human approves — editorial output is
   always a proposal, per the SOP).

## Entry `source` values

| value | meaning |
|-------|---------|
| `owned` | file is present in the bank folder, licensed/ours to use |
| `gen-sounds` | produced locally by `uv run gen-sounds` (sfx/music) |
| `to-source` | described but not yet obtained — a shopping-list item |
| `ai-generate` | intended to be generated (e.g. via the image engine) |

A dictionary entry with an empty `file` is a *placeholder*: the idea exists, the
asset doesn't yet. That's intentional — the bank doubles as a to-do list.

## Media is git-ignored

The `.json` dictionaries and our own `svg/` icons are committed. The `clips/`,
`audio/` and `icons/vendor/` folders are ignored (see the repo `.gitignore`) so we
never commit heavy, licensed, or third-party media. Keep the dictionary in sync
by hand or via a director skill.

## Growing a bank

Copy an existing entry, change the `id`, `tags`, `when_to_use`, and drop the file
in the sibling folder (or leave `file` empty as a placeholder). Keep `tags`
lower-case and generous — they are how the AI finds the entry.

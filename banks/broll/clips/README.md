# B-roll clips (git-ignored)

Drop b-roll video here; the files are **git-ignored** (only this README is
committed) so we never commit heavy or licensed footage. The catalogue the AI
reads is `../broll.json` — keep its `file` and `source` fields in sync with
what's in this folder.

Unlike SFX (synthesized) and icons (downloadable), **b-roll is real footage** —
it can't be generated from scratch. Populate it one of three ways:

1. **Your own clips** — drop them here and set `source: "owned"` in `broll.json`.
2. **Royalty-free stock** (CC0 / free-for-commercial). Good sources:
   - Pexels Video — https://www.pexels.com/videos/ (free API key)
   - Pixabay — https://pixabay.com/videos/ (free API key)
   - Coverr — https://coverr.co/ · Mixkit — https://mixkit.co/free-stock-video/
   - Wikimedia Commons — https://commons.wikimedia.org (public-domain / CC)
3. **AI-generated** — once the gated image/video engine is wired, set
   `source: "ai-generate"` (off by default; opt-in + key required).

## Bank wish-list → search terms

| bank id | search for |
|---------|-----------|
| `aerial-city-grid`      | "aerial city", "drone urban grid", "city golden hour" |
| `hands-on-tablet-map`   | "hands tablet map", "touch screen map ui" |
| `surveyor-field`        | "surveyor gps tripod", "land survey field" |
| `data-dashboard-scroll` | "analytics dashboard screen", "data charts ui" |
| `team-meeting-table`    | "team meeting screen", "office collaboration" |

After adding a clip, update its row in `../broll.json` (`file`, `duration`,
`source`).

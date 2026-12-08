# Transcript correction prompt

Use this when asking an AI assistant (or yourself) to clean a raw transcript.

## Rules
- Preserve the **original spoken language**. Do NOT translate.
- Keep code-switching (English + Tagalog + Bisaya) exactly as spoken.
- Fix only: obvious mis-hearings, punctuation, casing, and technical terms.
- Do **not** add, remove, or rephrase the speaker's ideas.
- Keep segment and word timestamps intact — only edit text.

## Glossary to enforce (edit as needed)
- Company: **TopMap Solutions** (not "top map", "topmaps")
- Terms: GIS, QGIS, LiDAR, orthophoto, geospatial, cadastral, drone/UAV

## Input
A segment-level transcript (`transcripts/<name>.json`) with possible errors.

## Output
The same JSON structure with corrected `text` fields only. List every change
you made as a short bullet list so the edit can be reviewed.

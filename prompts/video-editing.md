# Video editing plan prompt

Analyze a corrected transcript and propose a reviewable editing plan.

## Produce `edits/editing-plan.json` with:
- `hooks`: candidate opening lines (with timestamps)
- `remove`: ranges to cut (filler, long pauses, repeats) with reason + timestamps
- `keywords`: terms to highlight on screen
- `overlays`: suggested text overlays (text + timestamp)
- `clips`: potential short-form clips (start/end + why)
- `cta`: recommended call-to-action

## Hard rules
- NEVER fabricate statements or change meaning.
- Only reference timestamps that exist in the transcript.
- Every cut must include a human-readable `reason`.
- Output is a **proposal** — it must be reviewed before anything is applied.

---
name: editing-plan
description: Analyze a corrected transcript and propose a reviewable editing plan (hooks, cuts, keywords, overlays, short-form clips, CTA) saved to edits/editing-plan.json. Use when the user asks what to cut, for hooks, highlights, or clip ideas. Phase 4 — proposals only.
---

# Editing plan (Phase 4 — AI editorial assistance)

Follow `prompts/video-editing.md` (and `hook-generation.md`,
`content-repurposing.md` as needed). Produce a **proposal**, never auto-apply.

## Produce `edits/editing-plan.json`
Keys: `hooks`, `remove` (with `reason` + timestamps), `keywords`, `overlays`,
`clips`, `cta`. Every timestamp must exist in `transcripts/<name>.json`.

## Hard rules
- NEVER fabricate statements or change meaning.
- Every cut needs a human-readable `reason`.
- Keep the original spoken language.
- Present the plan for review; apply cuts only after the user approves. When
  cuts are applied, caption timestamps must be re-synced (re-run
  `generate_subtitles.py`, or re-transcribe the edited footage).

## Note
Phase 4 tooling is not fully built. You can still generate the plan JSON by
hand from the transcript and save it to `edits/editing-plan.json` for review.

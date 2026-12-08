# Claude skills for AI Video Studio

Project-scoped skills that let Claude Code operate this studio by following the
production SOP instead of improvising. Arranged by role:

| Skill | Trigger when you want to… | Phase |
|-------|---------------------------|-------|
| **video-studio** | start/route any video task (the entry point) | all |
| **transcribe-video** | turn a raw recording into transcript + SRT + captions | 1 |
| **correct-transcript** | review & fix a transcript (keep spoken language) | 1 |
| **editing-plan** | propose reviewable cuts/hooks/overlays | 4 |

How skills are discovered: Claude Code reads `.claude/skills/<name>/SKILL.md`.
Each has YAML frontmatter (`name`, `description`) used to decide when to load it.
`video-studio` is the orchestrator — it points Claude at the others.

These are **operator** skills (they run the existing pipeline). They do not
replace `docs/PRODUCTION-SOP.md`; they encode it so Claude follows it reliably.

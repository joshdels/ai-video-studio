# Claude skills for AI Video Studio

Project-scoped skills that let Claude Code operate this studio by following the
production SOP instead of improvising. Arranged by role.

**Operator** skills run the existing pipeline:

| Skill | Trigger when you want to… | Phase |
|-------|---------------------------|-------|
| **video-studio** | start/route any video task (the entry point) | all |
| **transcribe-video** | turn a raw recording into transcript + SRT + captions | 1 |
| **correct-transcript** | review & fix a transcript (keep spoken language) | 1 |
| **editing-plan** | propose reviewable cuts/hooks/overlays | 4 |

**Director** skills shape the creative look & structure (brand × style × banks):

| Skill | Trigger when you want to… | Phase |
|-------|---------------------------|-------|
| **style-direction** | pick/define the look & motion (`styles/<style>.json`) + brief | 3 |
| **apple-design** | a clean, premium, minimal design lens over the others | 3 |
| **slides** | title cards, big-text points, stat reveals, kinetic typography | 3 |
| **montage** | a b-roll-and-music cut, no talking head | 4 |
| **voiceover** | plan/produce narration (you record, or AI when enabled) | 4/5 |

How skills are discovered: Claude Code reads `.claude/skills/<name>/SKILL.md`.
Each has YAML frontmatter (`name`, `description`) used to decide when to load it.
`video-studio` is the orchestrator — it points Claude at the others.

The creative layer reads the data in `styles/`, `brands/` and `banks/` (see
`styles/STYLE.md` and `banks/README.md`). These skills do not replace
`docs/PRODUCTION-SOP.md`; they encode it so Claude follows it reliably.

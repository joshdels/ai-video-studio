# AI Video Studio

A lightweight, **local-first** toolkit for turning raw recordings into
professional short-form marketing, software-demo, and educational videos — for
TopMap Solutions and international geospatial consulting.

Human stays in creative control. No SaaS, no database, no cloud uploads.

> **Status:** Working end-to-end — the `edit` cut trims dead silence,
> transcribes, and **stages the cut, captions, brand and overlays into
> [Remotion](https://www.remotion.dev/)**, the single edit/render surface. You
> preview it live in Remotion Studio and `finalize` renders the final MP4.
> AI-generated overlays/icons and a one-shot renderer are planned — see
> [docs/ROADMAP.md](docs/ROADMAP.md).

## What it does
Raw recording → clean audio → **multilingual transcript** (English / Tagalog /
Bisaya; auto-detected, never translated) → `SRT` + word-level `captions.json` →
**staged into Remotion** (the cut as the background, captions, brand styling and
timed overlays) → preview → **render one final MP4**. Source media is never
modified.

## Quick start

> Prerequisites and the **Python 3.12 note** are in [docs/SETUP.md](docs/SETUP.md).
> You need [uv](https://docs.astral.sh/uv/) and [FFmpeg](https://ffmpeg.org/) on
> your `PATH`, plus [Node.js](https://nodejs.org/) for Remotion.

```bash
cd ai-video-studio

# 1. one-time environment (uv reads pyproject.toml and builds the venv)
uv sync
(cd remotion && npm install)     # one-time: the Remotion render surface

# 2. create a project
uv run produce init my-video --brand topmap --format shorts

# 3. drop your recording into:  workspace/projects/my-video/raw/

# 4. the full cut: trim dead silence -> transcribe -> stage into Remotion
uv run produce edit my-video

# 5. (optional) synthesize royalty-free music + SFX into assets/
uv run gen-sounds my-video

# 6. preview live, then render the final MP4
cd remotion && npm start          # Remotion Studio -> pick "StudioVideo"
uv run produce finalize my-video  # -> workspace/projects/my-video/output/*.FINAL.mp4
```

The finished video lands in `workspace/projects/my-video/output/*.FINAL.mp4`
with a double-clickable `PLAY final video.cmd` next to it.

## Commands

All commands run as `uv run produce <command>`.

| Command | What it does | Phase |
|---------|--------------|-------|
| `init <name>` | create an isolated project workspace | 1 |
| `add <name> <path>` | copy a recording into the project's `raw/` | 1 |
| `transcribe <name>` | audio → transcript + SRT + captions | 1 |
| `edit <name>` | **full cut:** trim dead silence → transcribe → stage into Remotion | 1 |
| `finalize <name>` | render the staged Remotion `StudioVideo` → `output/*.FINAL.mp4` | 1 |
| `demo <name>` | `edit` on a quick window (`demo-seconds`, default 120s) | 1 |
| `info <name>` | show project status and media | 1 |
| `gen-sounds <name>` | synthesize royalty-free music + SFX into `assets/` | 1 |
| `prepare <name>` | editing-plan driven prep | planned |

Common flags: `--language en|tl|ceb`, `--model tiny|base|small|medium|large-v3`,
`--device cpu|cuda`, `--source <file>`.

### The `edit` cut → Remotion
`edit` is the main flow. It trims the **dead silence** out of the recording (so
it holds attention from the first second), transcribes it in the spoken
language, generates word-level captions, and **stages everything into the
Remotion project**: the cut copied into `remotion/public/<name>/`, and the
captions, brand preset and any overlays written to `remotion/props/<name>.json`.
```bash
uv run produce add parcel-manager /path/to/parcel_manager.mp4
uv run produce edit parcel-manager
cd remotion && npm start                    # preview "StudioVideo" live
uv run produce finalize parcel-manager      # render -> output/*.FINAL.mp4
```
`edit` flags: `--seconds` (limit to a window), `--start` (offset),
`--no-silence` (keep pauses), `--brand`, `--model`, `--language`. Caption
grouping/colors come from the brand preset; timed overlays come from an optional
`edits/overlays.json` (the editing-plan skill writes these).

### Configuration
Paths, media extensions, and all defaults (model, device, caption words, silence
thresholds) live in `[tool.videostudio]` in **pyproject.toml**, and every value
is overridable with a `VIDEOSTUDIO_*` environment variable (e.g.
`VIDEOSTUDIO_MODEL=large-v3`, `VIDEOSTUDIO_SILENCE_DB=-35`). Nothing is
hard-coded and no absolute paths are baked in — the project root is discovered
dynamically.

## Export formats (planned renderer)
| Format | Resolution | Aspect |
|--------|-----------|--------|
| Shorts / Reels | 1080×1920 | 9:16 |
| Landscape | 1920×1080 | 16:9 |
| Square | 1080×1080 | 1:1 |
| Portrait | 1080×1350 | 4:5 |

## Project layout
```
src/videostudio/  pipeline package + `produce` CLI (config-driven)
pyproject.toml    uv deps + [tool.videostudio] settings
remotion/      the edit/render surface: StudioVideo composition (npm)
brands/        topmap / personal / consulting presets (JSON)
prompts/       reusable AI editorial prompts
workspace/     isolated per-video projects (git-ignored media)
docs/          setup, architecture, roadmap, SOP, troubleshooting
tests/         pytest suite
.claude/skills/ Claude Code skills that operate the studio
```

## Using it with Claude Code
This repo ships **project skills** (`.claude/skills/`) so Claude follows the
production SOP. Just describe the task ("transcribe my-video", "clean up the
transcript") and the **video-studio** skill routes to the right step. See
[.claude/skills/README.md](.claude/skills/README.md).

## Documentation
| File | Purpose |
|------|---------|
| [AGENTS.md](AGENTS.md) | Permanent engineering instructions |
| [docs/REMOTION.md](docs/REMOTION.md) | **How to use Remotion Studio** (preview, live controls, many videos) |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Technical design and decisions |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Development phases and progress |
| [README.md](README.md) | Installation and usage |
| [docs/PRODUCTION-SOP.md](docs/PRODUCTION-SOP.md) | Daily video production workflow |
| [docs/SETUP.md](docs/SETUP.md) | Environment setup (Windows) |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Common issues & fixes |

## Principles
KISS, DRY, separation of concerns. Preserve the original spoken language.
Never overwrite source media. Never upload private recordings without
permission. Pinned dependencies; free/open-source tools where practical.

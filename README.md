# AI Video Studio

A lightweight, **local-first** toolkit for turning raw recordings into
professional short-form marketing, software-demo, and educational videos — for
TopMap Solutions and international geospatial consulting.

Human stays in creative control. No SaaS, no database, no cloud uploads.

> **Status:** Working end-to-end — the `edit` cut trims dead silence,
> transcribes, burns animated captions, and hands you a **DaVinci Resolve
> project** (`.fcpxml`) for the final pass, which you can also **talk to** for
> edits via a local MCP server. Motion graphics, AI editorial, and a one-shot
> renderer are planned — see [docs/ROADMAP.md](docs/ROADMAP.md).

## What Phase 1 does
Raw recording → clean audio → **multilingual transcript** (English / Tagalog /
Bisaya) → `JSON`, `TXT`, `SRT`, and word-level `captions.json` ready for
Remotion later. Source media is never modified.

## Quick start

> Prerequisites and the **Python 3.12 note** are in [docs/SETUP.md](docs/SETUP.md).
> You need [uv](https://docs.astral.sh/uv/) and [FFmpeg](https://ffmpeg.org/) on
> your `PATH`, plus [DaVinci Resolve](https://www.blackmagicdesign.com/products/davinciresolve)
> to open the final project (see [docs/DAVINCI.md](docs/DAVINCI.md)).

```bash
cd ai-video-studio

# 1. one-time environment (uv reads pyproject.toml and builds the venv)
uv sync

# 2. create a project
uv run produce init my-video --brand topmap --format shorts

# 3. drop your recording into:  workspace/projects/my-video/raw/

# 4. the full cut: trim dead silence -> transcribe -> animated captions
#    -> a ready-to-open DaVinci Resolve project (.fcpxml)
uv run produce edit my-video

# 5. (optional) synthesize royalty-free music + SFX into assets/
uv run gen-sounds my-video

# 6. review status / outputs
uv run produce info my-video
```

Open `workspace/projects/my-video/output/*.fcpxml` in DaVinci Resolve
(`File > Import > Timeline`) for the final pass, then export. A shareable
captioned preview also lands in `previews/`. To edit Resolve conversationally,
run the MCP server (`uv run resolve-mcp`) — see [docs/DAVINCI.md](docs/DAVINCI.md).

## Commands

All commands run as `uv run produce <command>`.

| Command | What it does | Phase |
|---------|--------------|-------|
| `init <name>` | create an isolated project workspace | 1 |
| `add <name> <path>` | copy a recording into the project's `raw/` | 1 |
| `transcribe <name>` | audio → transcript + SRT + captions | 1 |
| `edit <name>` | **full cut:** trim dead silence → transcribe → animated captions → DaVinci `.fcpxml` | 1 |
| `demo <name>` | `edit` on a quick 120s window | 1 |
| `info <name>` | show project status and media | 1 |
| `resolve <name>` | hand the cut to DaVinci (live scripting, or `--file` for FCPXML) | 1 |
| `gen-sounds <name>` | synthesize royalty-free music + SFX into `assets/` | 1 |
| `prepare <name>` | editing-plan driven prep | planned |
| `render <name> --brand --format` | render final MP4 | planned |

Common flags: `--language en|tl|ceb`, `--model tiny|base|small|medium|large-v3`,
`--device cpu|cuda`, `--source <file>`.

### The `edit` cut → DaVinci Resolve
`edit` is the main flow. It trims the **dead silence** out of the recording (so
it holds attention from the first second), transcribes it in the spoken
language, burns a **pop-in + fade animated caption** preview, and assembles a
**ready-to-open DaVinci Resolve project** (`.fcpxml`) — the clean master on the
spine, the captions as an **editable subtitle track**, and any `assets/music`
+ `assets/sfx` files on audio lanes:
```bash
uv run produce add parcel-manager /path/to/parcel_manager.mp4
uv run produce edit parcel-manager --words 2
uv run gen-sounds parcel-manager            # optional royalty-free audio
# open:   workspace/projects/parcel-manager/output/parcel_manager.clip.tight.fcpxml
# share:  workspace/projects/parcel-manager/previews/parcel_manager.clip.captioned.mp4
```
Flags: `--seconds` (limit to a window), `--start` (offset), `--no-silence`
(keep pauses), `--words` (per caption), `--brand`, `--model`, `--language`.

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
remotion/      animated captions & motion graphics (Phase 2)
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

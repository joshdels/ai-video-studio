# Setup

Works on Linux, macOS, and Windows. Commands below are shell-agnostic; on
Windows use any terminal (PowerShell, Git Bash, or cmd).

## 1. Prerequisites

| Tool | Required | Notes |
|------|----------|-------|
| [uv](https://docs.astral.sh/uv/) | **yes** | manages Python, the venv, and deps |
| Python | 3.12 recommended | uv can install it for you (see note) |
| [FFmpeg](https://ffmpeg.org/) | **yes** | `ffmpeg` + `ffprobe` on your PATH |
| [Node.js](https://nodejs.org/) + npm | **yes** | Remotion is the edit/render surface (`npm install` in `remotion/`) |
| Git | yes | |

**Install uv:** see the [install guide](https://docs.astral.sh/uv/getting-started/installation/)
(`curl -LsSf https://astral.sh/uv/install.sh | sh`, `brew install uv`, or
`winget install astral-sh.uv`).

**Install FFmpeg:** your package manager has it — `apt install ffmpeg`,
`brew install ffmpeg`, `choco install ffmpeg`, or a static build from
<https://ffmpeg.org/download.html>. Verify:
```
ffmpeg -version
ffprobe -version
```

### ⚠ Python 3.12 note
`faster-whisper` depends on `ctranslate2`, which may not publish wheels for the
very newest Python yet — the install can fail to build. Pin this project to
3.12 (uv fetches it automatically):
```
uv python install 3.12
```

## 2. Sync the environment
The project is a uv package — deps and settings live in `pyproject.toml`.
```
cd ai-video-studio
uv sync --python 3.12      # builds the venv from pinned deps
(cd remotion && npm install)   # the Remotion render surface (one-time)
```
`uv sync` creates the virtual environment for you — no manual
`venv`/`activate`/`pip` needed. If install fails, see docs/TROUBLESHOOTING.md.

## 3. Verify
```
uv run produce --help
uv run produce init test-clip
# drop a short video into workspace/projects/test-clip/raw/
uv run produce edit test-clip
cd remotion && npm start       # preview the "StudioVideo" composition
uv run produce finalize test-clip
```

The first transcribe run downloads the Whisper model (cached afterwards). The
first Remotion render downloads a headless Chromium (cached afterwards).

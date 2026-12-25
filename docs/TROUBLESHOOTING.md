# Troubleshooting

## `ffmpeg not found`
Install FFmpeg via your package manager (`apt install ffmpeg`,
`brew install ffmpeg`, `choco install ffmpeg`) and open a new terminal so PATH
refreshes.

## `uv sync` fails building ctranslate2 / faster-whisper
Prebuilt wheels may not exist for the newest Python. Options:
1. **Best:** pin the project to Python 3.12: `uv sync --python 3.12`
   (see docs/SETUP.md).
2. Try an older pinned ctranslate2 that has a wheel for your version.
3. Temporarily use the `openai-whisper` package instead (slower, pure-Python
   friendly) — add an engine class in `src/videostudio/transcribe.py`.

## Paths with spaces
`pathlib` handles spaces fine. If a shell command fails on a path with spaces,
quote it: `cd "ai video studio"`.

## Changing defaults / paths
Everything is config-driven. Edit `[tool.videostudio]` in `pyproject.toml`, or
override per run with env vars, e.g. `VIDEOSTUDIO_MODEL=large-v3`,
`VIDEOSTUDIO_SILENCE_DB=-35`, `VIDEOSTUDIO_WORKSPACE=/data/projects`.

## Transcription is slow on CPU
Use a smaller model: `--model base` or `--model tiny`. Enable GPU with
`--device cuda` only if you have CUDA + a compatible ctranslate2 build.

## Bisaya/Cebuano output looks wrong
Expected — standard Whisper is unreliable for Cebuano. Use `--language tl` if it
misdetects, transcribe with `--model large-v3` for a better baseline, and correct
manually (prompts/transcript-correction.md).

## Wrong language detected
Force it: `uv run produce edit <name> --language tl`.

## Too much (or too little) gets trimmed as silence
Tune the threshold and minimum gap: `--no-silence` to keep everything, or set
`VIDEOSTUDIO_SILENCE_DB` (lower = more aggressive) and `VIDEOSTUDIO_SILENCE_MIN`.

## Remotion: `npx` not found / render fails immediately
Install [Node.js](https://nodejs.org/) and run `npm install` inside `remotion/`.
`produce finalize` shells out to `npx remotion render`; without `node_modules`
it warns and the render fails.

## Remotion: the video shows but captions/overlays are missing
Re-run `uv run produce edit <name>` to re-stage `remotion/props/<name>.json`,
then preview with `cd remotion && npm start` (pick **StudioVideo**). Check the
props file lists `captions` and `overlays`. Overlays only appear if you created
`workspace/projects/<name>/edits/overlays.json`.

## Remotion: "Cannot find the video / staticFile" during render
The cut must live under `remotion/public/<name>/`. `produce edit` copies it
there automatically — if you moved or renamed files, re-run `produce edit`.

## The final video is the wrong size or duration
Dimensions, fps and duration are probed from the cut by `studio.py` and written
into the props (`width`/`height`/`fps`/`durationInFrames`). If they look wrong,
confirm `ffprobe` works on the cut in `edits/` and re-run `produce edit`.

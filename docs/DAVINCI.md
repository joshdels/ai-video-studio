# DaVinci Resolve integration

DaVinci Resolve (20.3.3, Studio) is the edit surface for this studio. The
pipeline hands Resolve an **openable, editable** timeline two ways — a
self-contained `.fcpxml` you just open (no scripting needed), or a **live**
build over Resolve's scripting API — and a local **MCP server** lets you drive
edits conversationally ("import the captions", "drop the music in", "render it
out").

## The offline path (no scripting, recommended first)

`produce edit <project>` already emits a `.fcpxml` in `output/`. To (re)build it
any time:

```
uv run produce resolve <project> --file
```

Open it in Resolve with `File > Import > Timeline`. It carries the tight master
(video + audio), the captions as an editable subtitle track, and any
`assets/music` / `assets/sfx` on audio lanes. Generate royalty-free audio first
with `uv run gen-sounds <project>` (we never ship licensed sound).

Per AGENTS.md we do **not** build a custom editor — Resolve is the editor. We
only script it through its own Python API.

## One-time setup (required once per machine)

1. **Install the MCP + deps** into the uv env:
   ```
   uv sync --extra resolve
   ```
2. **Enable scripting in Resolve** (this is the step a script cannot do for
   you): open DaVinci Resolve →
   `Preferences → System → General → "External scripting using"` → set to
   **Local** → Save → relaunch Resolve. Until this is **Local**, the API
   returns nothing and you'll see *"DaVinci Resolve is not running (or scripting
   is disabled)"*.
3. Resolve must be **running** (past the Project Manager, with a project open)
   whenever you build a timeline or use the MCP tools.

The scripting API path and `fusionscript` library are **auto-discovered** from
the standard install location; override in `pyproject.toml`
(`[tool.videostudio.resolve]`) or via `RESOLVE_SCRIPT_API` / `RESOLVE_SCRIPT_LIB`
only for a non-standard install.

## Build a timeline from a cut

After `produce edit <project>` has produced a tight cut + transcript:

```
uv run produce resolve <project>
# or:  uv run resolve-build <project>
```

This creates a Resolve project/timeline with:

- **V1** — the tight, silence-trimmed master (`edits/*.tight.mp4`).
- **Subtitle track** — the segment `.srt` imported as a *native, editable*
  caption track (text lives in Resolve, not burned into the video).
- **Audio tracks** — any files you drop in `assets/music/` and `assets/sfx/`,
  appended automatically (balance/duck them on the Edit page).

Trims are already baked into the tight master; the editorial proposal lives in
`edits/editing-plan.json` (hooks, keywords, overlay/SFX/music cues) — review it,
never auto-translate.

## Talk to it (the MCP server)

`.mcp.json` at the repo root registers a stdio server (`uv run resolve-mcp`).
With Resolve running, an assistant can call:

| Tool | What it does |
|------|--------------|
| `list_projects` | studio projects in the workspace |
| `build_studio_timeline` | the full build above |
| `open_project` | open/create a project, report its timelines |
| `import_captions` | add the editable SRT subtitle track |
| `add_audio` (`music`/`sfx`) | place assets onto audio tracks |
| `timeline_items` | list clips with in/out in seconds |
| `render` | queue + start a render to `output/` with a preset |

## Limits (honest)

- **Scripting must be enabled in the GUI** (step 2) — not scriptable.
- Resolve's API has **no reliable ripple-trim or Text+-authoring** call, so
  fine trims and motion titles are done in the Edit/Fusion pages by hand. We use
  the editable SRT subtitle track for on-screen text instead of Text+.
- Music/SFX are **not shipped** (never commit media); drop your own licensed
  files into `assets/music` and `assets/sfx`.

# SFX audio (git-ignored)

The `.wav` files here are **royalty-free and synthesized locally** by
`soundgen` — we never ship or commit licensed audio (AGENTS.md). Only this
README is committed; the wavs are regenerable, so they're git-ignored.

Current set (see `../sfx.json` for tags + when-to-use):
`whoosh`, `click`, `pop`, `swoosh-up`, `ding`, `transition`.

## Regenerate

```bash
# into this bank (what produced the current set):
uv run python -c "from pathlib import Path; from videostudio import soundgen as sg; \
from videostudio.config import CONFIG; d=CONFIG.banks/'sfx'/'audio'; d.mkdir(parents=True,exist_ok=True); \
[sg._write_wav(d/f'{n}.wav', fn()) for n,fn in sg._SFX.items()]"

# or into a specific project's assets/ (the normal pipeline):
uv run gen-sounds <project>
```

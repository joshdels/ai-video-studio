"""Dynamic configuration for the AI Video Studio pipeline.

Nothing in the pipeline hard-codes a path, a folder name, a file extension or a
default any more. Everything resolves through the single :data:`CONFIG` object
built here, from three layers (later wins):

1. Built-in defaults (:data:`_DEFAULTS`).
2. ``[tool.videostudio]`` in the project's ``pyproject.toml``.
3. ``VIDEOSTUDIO_*`` environment variables.

Paths are resolved *relative to the project root*, which is discovered
dynamically (no absolute path is ever baked in): we walk up from the current
working directory, then from this file, looking for a ``pyproject.toml`` that
declares ``[tool.videostudio]`` (falling back to any ``pyproject.toml``). The
root can always be forced with ``VIDEOSTUDIO_ROOT``.

Standard library only, so every script can import it before the ML deps exist.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field, replace
from pathlib import Path

try:  # Python 3.11+
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - 3.10 fallback
    tomllib = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Built-in defaults -- the ONE place magic values live.
# ---------------------------------------------------------------------------
_DEFAULTS: dict = {
    "workspace": "workspace/projects",
    "brands": "brands",
    "styles": "styles",        # motion/direction presets (how it looks & moves)
    "banks": "banks",          # local asset dictionaries (b-roll, sfx, icons)
    "templates": "templates",  # reusable video recipes (brand+style+structure)
    "subdirs": ["raw", "audio", "transcripts", "edits",
                "assets", "previews", "output"],
    "video_exts": [".mp4", ".mov", ".mkv", ".avi", ".m4v", ".webm"],
    "audio_exts": [".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"],
    "remotion": {
        "dir": "remotion",
        "composition": "StudioVideo",
        "codec": "h264",
        "crf": 18,
    },
    "defaults": {
        "brand": "topmap",
        "style": "clean",        # default motion/direction preset (styles/<style>.json)
        "format": "shorts",
        "engine": "faster-whisper",
        "model": "small",
        "device": "cpu",
        "language": "",          # "" => auto-detect (never auto-translate)
        "words_per": 2,
        "demo_seconds": 120.0,   # default window for the `demo` quick cut
        "sample_rate": 16000,
        # dead-silence trimming (a tight, attention-holding cut)
        "silence_db": -30.0,     # below this level counts as silence
        "silence_min": 0.6,      # only cut gaps longer than this (seconds)
        "keep_pad": 0.08,        # breathing room kept around speech (seconds)
    },
}

# env var  ->  (dotted config key, caster)
_ENV_MAP: dict[str, tuple[str, type]] = {
    "VIDEOSTUDIO_WORKSPACE": ("workspace", str),
    "VIDEOSTUDIO_BRANDS": ("brands", str),
    "VIDEOSTUDIO_STYLES": ("styles", str),
    "VIDEOSTUDIO_BANKS": ("banks", str),
    "VIDEOSTUDIO_TEMPLATES": ("templates", str),
    "VIDEOSTUDIO_BRAND": ("defaults.brand", str),
    "VIDEOSTUDIO_STYLE": ("defaults.style", str),
    "VIDEOSTUDIO_FORMAT": ("defaults.format", str),
    "VIDEOSTUDIO_ENGINE": ("defaults.engine", str),
    "VIDEOSTUDIO_MODEL": ("defaults.model", str),
    "VIDEOSTUDIO_DEVICE": ("defaults.device", str),
    "VIDEOSTUDIO_LANGUAGE": ("defaults.language", str),
    "VIDEOSTUDIO_WORDS_PER": ("defaults.words_per", int),
    "VIDEOSTUDIO_DEMO_SECONDS": ("defaults.demo_seconds", float),
    "VIDEOSTUDIO_SAMPLE_RATE": ("defaults.sample_rate", int),
    "VIDEOSTUDIO_SILENCE_DB": ("defaults.silence_db", float),
    "VIDEOSTUDIO_SILENCE_MIN": ("defaults.silence_min", float),
    "VIDEOSTUDIO_KEEP_PAD": ("defaults.keep_pad", float),
}


# ---------------------------------------------------------------------------
# Root discovery (relative-path friendly, never a baked-in absolute path)
# ---------------------------------------------------------------------------
def _looks_like_root(d: Path, *, must_declare: bool) -> bool:
    py = d / "pyproject.toml"
    if not py.is_file():
        return False
    if not must_declare:
        return True
    try:
        text = py.read_text(encoding="utf-8")
    except OSError:
        return False
    return "[tool.videostudio]" in text


def _search_up(start: Path, *, must_declare: bool) -> Path | None:
    for d in (start, *start.parents):
        if _looks_like_root(d, must_declare=must_declare):
            return d
    return None


def find_project_root() -> Path:
    """Locate the studio project root dynamically.

    Order: ``$VIDEOSTUDIO_ROOT`` -> nearest ancestor (of CWD, then of this
    file) declaring ``[tool.videostudio]`` -> nearest ancestor with any
    ``pyproject.toml`` -> the package's grandparent as a last resort.
    """
    env = os.environ.get("VIDEOSTUDIO_ROOT")
    if env:
        return Path(env).expanduser().resolve()

    here = Path(__file__).resolve()
    starts = (Path.cwd().resolve(), here.parent)
    for must in (True, False):
        for start in starts:
            found = _search_up(start, must_declare=must)
            if found:
                return found
    # src/videostudio/config.py -> project root
    return here.parent.parent.parent


# ---------------------------------------------------------------------------
# Config object
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Defaults:
    brand: str = "topmap"
    style: str = "clean"
    format: str = "shorts"
    engine: str = "faster-whisper"
    model: str = "small"
    device: str = "cpu"
    language: str = ""           # "" => auto-detect
    words_per: int = 2
    demo_seconds: float = 120.0
    sample_rate: int = 16000
    silence_db: float = -30.0
    silence_min: float = 0.6
    keep_pad: float = 0.08


@dataclass(frozen=True)
class Remotion:
    dir: str = "remotion"
    composition: str = "StudioVideo"
    codec: str = "h264"
    crf: int = 18


@dataclass(frozen=True)
class StudioConfig:
    root: Path
    workspace: Path
    brands: Path
    styles: Path
    banks: Path
    templates: Path
    subdirs: tuple[str, ...]
    video_exts: frozenset[str]
    audio_exts: frozenset[str]
    remotion: Remotion = field(default_factory=Remotion)
    defaults: Defaults = field(default_factory=Defaults)

    @property
    def remotion_dir(self) -> Path:
        return _as_path(self.root, self.remotion.dir)

    @property
    def media_exts(self) -> frozenset[str]:
        return self.video_exts | self.audio_exts

    def rel(self, path: Path) -> str:
        """Render *path* relative to the project root when possible."""
        path = Path(path)
        try:
            return str(path.resolve().relative_to(self.root))
        except (ValueError, OSError):
            return str(path)


# ---------------------------------------------------------------------------
# Loading / merging
# ---------------------------------------------------------------------------
def _read_pyproject_table(root: Path) -> dict:
    py = root / "pyproject.toml"
    if not py.is_file() or tomllib is None:
        return {}
    try:
        with open(py, "rb") as f:
            data = tomllib.load(f)
    except (OSError, ValueError):
        return {}
    return data.get("tool", {}).get("videostudio", {}) or {}


def _deep_merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _normalize_keys(table: dict) -> dict:
    """Accept TOML's kebab-case keys as well as snake_case."""
    out: dict = {}
    for k, v in table.items():
        key = k.replace("-", "_")
        out[key] = _normalize_keys(v) if isinstance(v, dict) else v
    return out


def _apply_env(merged: dict) -> dict:
    for env, (dotted, cast) in _ENV_MAP.items():
        raw = os.environ.get(env)
        if raw is None:
            continue
        target = merged
        *parents, leaf = dotted.split(".")
        for p in parents:
            target = target.setdefault(p, {})
        try:
            target[leaf] = cast(raw)
        except (TypeError, ValueError):
            target[leaf] = raw
    return merged


def _as_path(root: Path, value: str) -> Path:
    p = Path(value).expanduser()
    return p if p.is_absolute() else (root / p)


def load_config() -> StudioConfig:
    root = find_project_root()
    merged = _deep_merge(_DEFAULTS, _normalize_keys(_read_pyproject_table(root)))
    merged = _apply_env(merged)

    d = merged.get("defaults", {})
    known = Defaults().__dict__
    defaults = Defaults(**{k: d[k] for k in known if k in d})

    r = merged.get("remotion", {})
    known_r = Remotion().__dict__
    remotion = Remotion(**{k: r[k] for k in known_r if k in r})

    return StudioConfig(
        root=root,
        workspace=_as_path(root, merged["workspace"]),
        brands=_as_path(root, merged["brands"]),
        styles=_as_path(root, merged["styles"]),
        banks=_as_path(root, merged["banks"]),
        templates=_as_path(root, merged["templates"]),
        subdirs=tuple(merged["subdirs"]),
        video_exts=frozenset(e.lower() for e in merged["video_exts"]),
        audio_exts=frozenset(e.lower() for e in merged["audio_exts"]),
        remotion=remotion,
        defaults=defaults,
    )


# Eager singleton -- cheap, and every module shares one resolved view.
CONFIG: StudioConfig = load_config()


def reload() -> StudioConfig:
    """Re-read config (e.g. after env/pyproject changes). Returns new CONFIG."""
    global CONFIG
    CONFIG = load_config()
    return CONFIG


__all__ = ["CONFIG", "StudioConfig", "Defaults", "Remotion", "load_config",
           "reload", "find_project_root", "replace"]

"""Shared helpers for the AI Video Studio pipeline.

Standard-library only so every script imports it even before the ML deps are
installed. All paths flow from :data:`videostudio.config.CONFIG`; nothing here
hard-codes a location.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from .config import CONFIG


# ---------------------------------------------------------------------------
# Paths (resolved dynamically from config)
# ---------------------------------------------------------------------------
def workspace() -> Path:
    return CONFIG.workspace


def brands_dir() -> Path:
    return CONFIG.brands


def project_dir(name: str) -> Path:
    """Return the workspace path for a project (does not create it)."""
    return CONFIG.workspace / name


def require_project(name: str) -> Path:
    """Return an existing project dir or exit with a helpful message."""
    p = project_dir(name)
    if not p.is_dir():
        fail(
            f"Project '{name}' not found at {CONFIG.rel(p)}.\n"
            f"Create it first:  uv run produce init {name}"
        )
    return p


# ---------------------------------------------------------------------------
# Terminal output
# ---------------------------------------------------------------------------
def info(msg: str) -> None:
    print(f"[studio] {msg}")


def step(msg: str) -> None:
    print(f"\n==> {msg}")


def warn(msg: str) -> None:
    print(f"[warn] {msg}", file=sys.stderr)


def fail(msg: str, code: int = 1) -> "None":
    print(f"[error] {msg}", file=sys.stderr)
    raise SystemExit(code)


# ---------------------------------------------------------------------------
# FFmpeg
# ---------------------------------------------------------------------------
def ffmpeg_bin(name: str = "ffmpeg") -> str:
    """Return the ffmpeg/ffprobe executable path or exit with install help."""
    exe = shutil.which(name)
    if exe:
        return exe
    fail(
        f"'{name}' was not found on your PATH.\n"
        "Install FFmpeg (see docs/SETUP.md). On Windows with Chocolatey:\n"
        "    choco install ffmpeg -y\n"
        "Then open a NEW terminal so PATH refreshes."
    )
    return ""  # unreachable


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    """Run a subprocess, echoing a readable command line first."""
    printable = " ".join(f'"{c}"' if " " in str(c) else str(c) for c in cmd)
    info(f"$ {printable}")
    return subprocess.run(cmd, check=True, **kwargs)


def ffprobe_json(path: Path) -> dict:
    """Return ffprobe format+stream metadata for a media file as a dict."""
    exe = ffmpeg_bin("ffprobe")
    out = subprocess.run(
        [exe, "-v", "error", "-print_format", "json",
         "-show_format", "-show_streams", str(path)],
        check=True, capture_output=True, text=True,
    )
    return json.loads(out.stdout)


def media_duration(path: Path) -> float:
    """Best-effort media duration in seconds (0.0 if unknown)."""
    try:
        meta = ffprobe_json(path)
        return float(meta.get("format", {}).get("duration", 0) or 0)
    except Exception:
        return 0.0


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------
def read_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    info(f"wrote {CONFIG.rel(path)}")


def load_brand(brand_name: str | None) -> dict | None:
    """Load a brand preset from the configured brands dir, or None."""
    if not brand_name:
        return None
    bpath = brands_dir() / f"{brand_name}.json"
    if bpath.is_file():
        return read_json(bpath)
    info(f"brand '{brand_name}' not found in {CONFIG.rel(brands_dir())}, using defaults")
    return None

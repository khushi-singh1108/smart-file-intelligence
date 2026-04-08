"""
Helper functions: safe paths, timestamped filenames, directory helpers.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from smart_file_intelligence.config import TIMESTAMP_FORMAT


def ensure_dir(path: Path) -> None:
    """Create directory if it does not exist (parents included)."""
    path.mkdir(parents=True, exist_ok=True)


def build_timestamped_filename(path: Path) -> str:
    """
    Build a new filename: original_stem + _YYYYMMDD_HHMMSS + suffix.
    Keeps the original extension.
    """
    ts = datetime.now().strftime(TIMESTAMP_FORMAT)
    return f"{path.stem}_{ts}{path.suffix}"


def unique_destination(dest_dir: Path, filename: str) -> Path:
    """
    If dest_dir/filename exists, append _2, _3, ... before the extension.
    """
    candidate = dest_dir / filename
    if not candidate.exists():
        return candidate

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    n = 2
    while True:
        alt = dest_dir / f"{stem}_{n}{suffix}"
        if not alt.exists():
            return alt
        n += 1


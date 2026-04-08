"""
Scan a folder, classify files, rename with timestamps, and move into category folders.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path

from smart_file_intelligence.classifier import classify_file
from smart_file_intelligence.config import SOURCE_FOLDER
from smart_file_intelligence.logger import get_logger
from smart_file_intelligence.utils import (
    build_timestamped_filename,
    ensure_dir,
    unique_destination,
)


def _log():
    """Lazy logger so handlers exist after entrypoints call setup_logging()."""
    return get_logger()


@dataclass
class RunStats:
    """Counters for a single organize run."""

    scanned: int = 0
    moved: int = 0
    skipped: int = 0
    errors: int = 0
    dry_run: bool = False
    details: list[str] = field(default_factory=list)


def _iter_files_to_process(root: Path) -> list[Path]:
    """Only regular files directly under root (not in subfolders)."""
    if not root.is_dir():
        return []
    return sorted(p for p in root.iterdir() if p.is_file())


def organize(source: Path | None = None, dry_run: bool = False) -> RunStats:
    """
    Organize files from the source directory into category subfolders.

    - Missing source folder: created empty (or logged if creation fails).
    - Permission errors: logged, counted in errors.
    - dry_run: no moves; actions are only logged.
    """
    root = source if source is not None else SOURCE_FOLDER
    stats = RunStats(dry_run=dry_run)

    try:
        root.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        _log().error("Cannot create or access source folder %s: %s", root, e)
        stats.errors += 1
        stats.details.append(f"FATAL: source folder unavailable: {e}")
        return stats

    files = _iter_files_to_process(root)
    stats.scanned = len(files)

    if stats.scanned == 0:
        _log().info("No files to process in %s", root)
        stats.details.append("No files in source folder.")
        return stats

    mode = "DRY RUN" if dry_run else "LIVE"
    _log().info("Starting organize (%s) — %s file(s) in %s", mode, stats.scanned, root)

    for src in files:
        # Hidden / system dotfiles: do not move (keeps .gitkeep etc. in place if any)
        if src.name.startswith("."):
            _log().info("Skipped (hidden file): %s", src.name)
            stats.skipped += 1
            stats.details.append(f"Skipped: {src.name} (hidden)")
            continue

        category = classify_file(src)
        dest_dir = root / category
        new_name = build_timestamped_filename(src)
        dest_path = unique_destination(dest_dir, new_name)

        if dry_run:
            _log().info(
                "[dry-run] Would move: %s -> %s (category=%s)",
                src.name,
                dest_path.relative_to(root),
                category,
            )
            stats.moved += 1
            stats.details.append(
                f"Would move: {src.name} -> {dest_path.relative_to(root)}"
            )
            continue

        try:
            ensure_dir(dest_dir)
            shutil.move(str(src), str(dest_path))
            _log().info(
                "Moved: %s -> %s",
                src.name,
                dest_path.relative_to(root),
            )
            stats.moved += 1
            stats.details.append(f"Moved: {src.name} -> {dest_path.relative_to(root)}")
        except OSError as e:
            _log().error(
                "Failed to move %s to %s: %s",
                src,
                dest_path,
                e,
            )
            stats.errors += 1
            stats.details.append(f"ERROR: {src.name} — {e}")

    _log().info(
        "Finished organize (%s): scanned=%s, moved=%s, skipped=%s, errors=%s",
        mode,
        stats.scanned,
        stats.moved,
        stats.skipped,
        stats.errors,
    )
    return stats


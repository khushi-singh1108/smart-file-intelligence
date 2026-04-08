"""
Smart File Intelligence System — entry point.

Run: python main.py
Options: --dry-run, --source PATH
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from smart_file_intelligence.config import SOURCE_FOLDER
from smart_file_intelligence.logger import setup_logging
from smart_file_intelligence.organizer import organize


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organize files in a folder by type and keywords (with timestamp rename).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate: log what would happen without moving files.",
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=None,
        help=f"Folder to scan (default: {SOURCE_FOLDER})",
    )
    return parser.parse_args()


def print_summary(stats) -> None:
    """Human-readable summary after a run."""
    print()
    print("=" * 50)
    print("  Smart File Intelligence — Run Summary")
    print("=" * 50)
    print(f"  Mode:        {'DRY RUN (no files moved)' if stats.dry_run else 'LIVE'}")
    print(f"  Files found: {stats.scanned}")
    print(f"  Processed:   {stats.moved}")
    print(f"  Skipped:     {stats.skipped}")
    print(f"  Errors:      {stats.errors}")
    print("=" * 50)
    print()


def main() -> int:
    args = parse_args()
    setup_logging()

    source = args.source if args.source is not None else SOURCE_FOLDER
    stats = organize(source=source, dry_run=args.dry_run)
    print_summary(stats)

    if stats.errors > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

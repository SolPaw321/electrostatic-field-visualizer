"""
Clean temporary Python project files.

This script removes common generated files and directories:

- __pycache__/
- .pytest_cache/
- .mypy_cache/
- .ruff_cache/
- *.pyc
- *.pyo

Recommended usage from project root:

    python scripts/clean_project.py

Dry run:

    python scripts/clean_project.py --dry-run
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from typing import Sequence


PROJECT_ROOT = Path(__file__).resolve().parents[1]


DEFAULT_DIR_NAMES_TO_REMOVE = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}

DEFAULT_FILE_SUFFIXES_TO_REMOVE = {
    ".pyc",
    ".pyo",
}


def clean_project(
    root: Path = PROJECT_ROOT,
    dry_run: bool = False,
) -> tuple[list[Path], list[Path]]:
    """
    Clean generated files and directories.

    Returns
    -------
    tuple[list[Path], list[Path]]
        Removed directories and removed files.
    """

    removed_dirs: list[Path] = []
    removed_files: list[Path] = []

    for path in sorted(root.rglob("*"), key=lambda item: len(item.parts), reverse=True):
        if path.is_dir() and path.name in DEFAULT_DIR_NAMES_TO_REMOVE:
            if not dry_run:
                shutil.rmtree(path)

            removed_dirs.append(path)
            continue

        if path.is_file() and path.suffix in DEFAULT_FILE_SUFFIXES_TO_REMOVE:
            if not dry_run:
                path.unlink()

            removed_files.append(path)

    return removed_dirs, removed_files


def main(argv: Sequence[str] | None = None) -> int:
    """
    Parse command-line arguments and clean project.
    """

    args = _parse_args(argv)

    removed_dirs, removed_files = clean_project(
        root=PROJECT_ROOT,
        dry_run=args.dry_run,
    )

    action = "Would remove" if args.dry_run else "Removed"

    print(f"{action} directories:")

    for path in removed_dirs:
        print(f"  - {path}")

    print(f"{action} files:")

    for path in removed_files:
        print(f"  - {path}")

    print(
        f"Summary: {len(removed_dirs)} directories, "
        f"{len(removed_files)} files."
    )

    return 0


def _parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="clean_project",
        description="Remove temporary Python files from the project.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be removed without deleting anything.",
    )

    return parser.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(main())
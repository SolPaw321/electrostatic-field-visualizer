"""
Command-line entry point for the Electrostatic Field Visualizer.

This module should stay small. The actual application startup logic belongs
to ``app.py``.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Sequence

from electrostatic_field_visualizer.app import run_app


def main(argv: Sequence[str] | None = None) -> int:
    """
    Parse command-line arguments and start the application.
    """

    args = _parse_args(argv)

    log_level = logging.DEBUG if args.debug else logging.INFO

    return run_app(
        log_level=log_level,
        log_file=args.log_file,
    )


def _parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """
    Parse command-line arguments.
    """

    parser = argparse.ArgumentParser(
        prog="electrostatic-field-visualizer",
        description=(
            "Visualize electrostatic potential, electric field vectors and "
            "test particle motion for systems of point charges."
        ),
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging.",
    )

    parser.add_argument(
        "--log-file",
        type=Path,
        default=None,
        help="Optional path to a log file.",
    )

    return parser.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
"""
Run the Electrostatic Field Visualizer application.

This script is a convenience launcher for development.

Recommended usage from project root:

    python scripts/run_app.py

Alternatively, if the package is installed:

    python -m electrostatic_field_visualizer.main
"""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _ensure_project_root_on_path() -> None:
    """
    Ensure that the local project package can be imported.

    This makes the script work even if the project is not installed with:

        pip install -e .
    """

    project_root_str = str(PROJECT_ROOT)

    if project_root_str not in sys.path:
        sys.path.insert(0, project_root_str)


def main() -> int:
    """
    Start the application.
    """

    _ensure_project_root_on_path()

    from electrostatic_field_visualizer.main import main as app_main

    return app_main([])


if __name__ == "__main__":
    raise SystemExit(main())
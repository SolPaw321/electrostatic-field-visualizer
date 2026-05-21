"""
Run selected demo project file and display it with Matplotlib.

Usage from project root:

    python scripts/run_demo.py examples/projects/dipole.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _ensure_project_root_on_path() -> None:
    project_root_str = str(PROJECT_ROOT)

    if project_root_str not in sys.path:
        sys.path.insert(0, project_root_str)


_ensure_project_root_on_path()

from electrostatic_field_visualizer.io.project_loader import load_project
from electrostatic_field_visualizer.numerics.solvers import solve_static_field
from electrostatic_field_visualizer.visualization.field_plotter import ElectrostaticPlotter
from electrostatic_field_visualizer.visualization.plot_config import PlotConfig


def run_demo(path: Path) -> None:
    """
    Load demo project, compute field and show plot.
    """

    state = load_project(path)

    solution = solve_static_field(
        charge_system=state.charge_system,
        settings=state.settings,
        compute_potential=True,
        compute_field=True,
        field_from_potential=False,
    )

    fig, ax = plt.subplots(figsize=(8, 7))

    plotter = ElectrostaticPlotter(
        config=PlotConfig.from_settings(state.settings),
    )

    plotter.plot_solution(
        ax=ax,
        solution=solution,
        charge_system=state.charge_system,
        test_particle=state.test_particle,
        show_potential=True,
        show_potential_lines=True,
        show_vectors=True,
        vector_density=8,
        normalize_vectors=True,
        add_colorbar=True,
        clear=True,
    )

    plt.show()


def main(argv: Sequence[str] | None = None) -> int:
    args = _parse_args(argv)

    path = Path(args.path)

    if not path.exists():
        print(f"Plik nie istnieje: {path}")
        return 1

    run_demo(path)
    return 0


def _parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="run_demo",
        description="Load and visualize a demo project file.",
    )

    parser.add_argument(
        "path",
        type=Path,
        help="Path to demo JSON project file.",
    )

    return parser.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(main())
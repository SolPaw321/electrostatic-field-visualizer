"""
Generate demo project files.

This script creates example electrostatic configurations and saves them as
JSON project files.

Recommended usage from project root:

    python scripts/generate_demo_data.py

Optional usage:

    python scripts/generate_demo_data.py --output-dir examples/projects
    python scripts/generate_demo_data.py --no-overwrite
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Callable, Sequence


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "examples" / "projects"


def _ensure_project_root_on_path() -> None:
    """
    Ensure that the local project package can be imported.

    This makes the script work even if the project is not installed with:

        pip install -e .
    """

    project_root_str = str(PROJECT_ROOT)

    if project_root_str not in sys.path:
        sys.path.insert(0, project_root_str)


_ensure_project_root_on_path()

from electrostatic_field_visualizer.config.settings import DEFAULT_APP_SETTINGS
from electrostatic_field_visualizer.domain.charge import Charge
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.io.project_saver import ProjectSaver


DemoFactory = Callable[[], SimulationState]


def create_single_positive_charge_demo() -> SimulationState:
    """
    Create demo with one positive source charge.
    """

    charge_system = ChargeSystem(
        charges=[
            Charge(
                q=5.0e-9,
                x=0.0,
                y=0.0,
                label="Q+",
            ),
        ],
        max_charges=DEFAULT_APP_SETTINGS.charges.max_charges,
    )

    return SimulationState(
        charge_system=charge_system,
        settings=DEFAULT_APP_SETTINGS,
    )


def create_single_negative_charge_demo() -> SimulationState:
    """
    Create demo with one negative source charge.
    """

    charge_system = ChargeSystem(
        charges=[
            Charge(
                q=-5.0e-9,
                x=0.0,
                y=0.0,
                label="Q-",
            ),
        ],
        max_charges=DEFAULT_APP_SETTINGS.charges.max_charges,
    )

    return SimulationState(
        charge_system=charge_system,
        settings=DEFAULT_APP_SETTINGS,
    )


def create_dipole_demo() -> SimulationState:
    """
    Create electric dipole demo.
    """

    charge_system = ChargeSystem(
        charges=[
            Charge(
                q=5.0e-9,
                x=-2.0,
                y=0.0,
                label="Q+",
            ),
            Charge(
                q=-5.0e-9,
                x=2.0,
                y=0.0,
                label="Q-",
            ),
        ],
        max_charges=DEFAULT_APP_SETTINGS.charges.max_charges,
    )

    test_particle = TestParticle(
        q=1.0e-9,
        m=1.0e-3,
        x=0.0,
        y=3.0,
        vx=0.0,
        vy=0.0,
        label="test particle",
    )

    return SimulationState(
        charge_system=charge_system,
        test_particle=test_particle,
        settings=DEFAULT_APP_SETTINGS,
    )


def create_quadrupole_demo() -> SimulationState:
    """
    Create quadrupole demo.
    """

    charge_system = ChargeSystem(
        charges=[
            Charge(
                q=5.0e-9,
                x=-2.0,
                y=-2.0,
                label="Q1+",
            ),
            Charge(
                q=-5.0e-9,
                x=2.0,
                y=-2.0,
                label="Q2-",
            ),
            Charge(
                q=-5.0e-9,
                x=-2.0,
                y=2.0,
                label="Q3-",
            ),
            Charge(
                q=5.0e-9,
                x=2.0,
                y=2.0,
                label="Q4+",
            ),
        ],
        max_charges=DEFAULT_APP_SETTINGS.charges.max_charges,
    )

    return SimulationState(
        charge_system=charge_system,
        settings=DEFAULT_APP_SETTINGS,
    )


def create_test_particle_motion_demo() -> SimulationState:
    """
    Create demo focused on test particle motion.
    """

    charge_system = ChargeSystem(
        charges=[
            Charge(
                q=8.0e-9,
                x=-3.0,
                y=0.0,
                label="Q1+",
            ),
            Charge(
                q=-8.0e-9,
                x=3.0,
                y=0.0,
                label="Q2-",
            ),
        ],
        max_charges=DEFAULT_APP_SETTINGS.charges.max_charges,
    )

    test_particle = TestParticle(
        q=1.0e-9,
        m=2.0e-3,
        x=0.0,
        y=4.0,
        vx=1.0,
        vy=0.0,
        label="test particle",
    )

    return SimulationState(
        charge_system=charge_system,
        test_particle=test_particle,
        settings=DEFAULT_APP_SETTINGS,
    )


DEMOS: dict[str, DemoFactory] = {
    "single_positive_charge": create_single_positive_charge_demo,
    "single_negative_charge": create_single_negative_charge_demo,
    "dipole": create_dipole_demo,
    "quadrupole": create_quadrupole_demo,
    "test_particle_motion": create_test_particle_motion_demo,
}


def generate_demo_files(
    output_dir: Path,
    overwrite: bool = True,
    selected_demos: Sequence[str] | None = None,
) -> list[Path]:
    """
    Generate selected demo project files.
    """

    output_dir.mkdir(parents=True, exist_ok=True)

    saver = ProjectSaver()
    saved_paths: list[Path] = []

    demo_names = selected_demos if selected_demos is not None else tuple(DEMOS.keys())

    for demo_name in demo_names:
        if demo_name not in DEMOS:
            raise ValueError(f"Unknown demo name: {demo_name!r}")

        state = DEMOS[demo_name]()
        path = output_dir / f"{demo_name}.json"

        saved_path = saver.save(
            state=state,
            path=path,
            overwrite=overwrite,
        )

        saved_paths.append(saved_path)

    return saved_paths


def main(argv: Sequence[str] | None = None) -> int:
    """
    Parse command-line arguments and generate demo files.
    """

    args = _parse_args(argv)

    output_dir = Path(args.output_dir).resolve()
    overwrite = not args.no_overwrite

    try:
        saved_paths = generate_demo_files(
            output_dir=output_dir,
            overwrite=overwrite,
            selected_demos=args.demo,
        )

    except Exception as error:
        print(f"Failed to generate demo files: {type(error).__name__}: {error}")
        return 1

    print("Generated demo files:")

    for path in saved_paths:
        print(f"  - {path}")

    return 0


def _parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="generate_demo_data",
        description="Generate demo project files for Electrostatic Field Visualizer.",
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Output directory for generated project files.",
    )

    parser.add_argument(
        "--no-overwrite",
        action="store_true",
        help="Do not overwrite existing demo files.",
    )

    parser.add_argument(
        "--demo",
        choices=tuple(DEMOS.keys()),
        nargs="*",
        default=None,
        help="Selected demo names. If omitted, all demos are generated.",
    )

    return parser.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(main())
"""
Common pytest fixtures.

The path setup supports both project layouts:

1. package directly in project root:
   electrostatic_field_visualizer/

2. src layout:
   src/electrostatic_field_visualizer/
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if SRC_ROOT.exists():
    sys.path.insert(0, str(SRC_ROOT))
else:
    sys.path.insert(0, str(PROJECT_ROOT))


from electrostatic_field_visualizer.domain.charge import Charge
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.numerics.grid import Grid2D, create_grid


@pytest.fixture
def positive_charge() -> Charge:
    return Charge(
        q=1.0e-9,
        x=0.0,
        y=0.0,
        label="Q+",
    )


@pytest.fixture
def negative_charge() -> Charge:
    return Charge(
        q=-1.0e-9,
        x=1.0,
        y=0.0,
        label="Q-",
    )


@pytest.fixture
def single_charge_system(positive_charge: Charge) -> ChargeSystem:
    return ChargeSystem(
        charges=[positive_charge],
        max_charges=6,
    )


@pytest.fixture
def dipole_system(
    positive_charge: Charge,
    negative_charge: Charge,
) -> ChargeSystem:
    return ChargeSystem(
        charges=[positive_charge, negative_charge],
        max_charges=6,
    )


@pytest.fixture
def test_particle() -> TestParticle:
    return TestParticle(
        q=1.0e-9,
        m=1.0e-3,
        x=0.0,
        y=0.0,
        vx=1.0,
        vy=-2.0,
        label="test particle",
    )


@pytest.fixture
def simple_grid() -> Grid2D:
    return create_grid(
        x_min=-1.0,
        x_max=1.0,
        y_min=-1.0,
        y_max=1.0,
        points_x=11,
        points_y=11,
    )


@pytest.fixture
def sample_arrays() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x_values = np.linspace(-1.0, 1.0, 5)
    y_values = np.linspace(-1.0, 1.0, 5)
    x, y = np.meshgrid(x_values, y_values, indexing="xy")
    values = x + 2.0 * y

    return x, y, values
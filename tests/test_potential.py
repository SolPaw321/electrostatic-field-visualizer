"""
Tests for electric potential domain model and physics functions.
"""

from __future__ import annotations

import numpy as np
import pytest

from electrostatic_field_visualizer.config.constants import COULOMB_CONSTANT
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.numerics.grid import Grid2D
from electrostatic_field_visualizer.physics.electrostatics import (
    potential_at_point,
    potential_on_grid,
)


def test_potential_object_creation(sample_arrays: tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    x, y, values = sample_arrays

    potential = Potential(x=x, y=y, values=values)

    assert potential.shape == values.shape
    assert potential.min_value == pytest.approx(np.min(values))
    assert potential.max_value == pytest.approx(np.max(values))


def test_potential_rejects_shape_mismatch() -> None:
    x = np.zeros((2, 2))
    y = np.zeros((2, 2))
    values = np.zeros((3, 3))

    with pytest.raises(ValueError):
        Potential(x=x, y=y, values=values)


def test_potential_clipping(sample_arrays: tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    x, y, values = sample_arrays
    potential = Potential(x=x, y=y, values=values)

    clipped = potential.clipped(max_abs_value=0.5)

    assert np.max(clipped.values) <= 0.5
    assert np.min(clipped.values) >= -0.5


def test_potential_at_unit_distance_for_single_charge(
    single_charge_system: ChargeSystem,
) -> None:
    value = potential_at_point(
        x=1.0,
        y=0.0,
        charge_system=single_charge_system,
        epsilon_r=1.0,
        softening_length=0.0,
    )

    expected = COULOMB_CONSTANT * 1.0e-9

    assert value == pytest.approx(expected)


def test_potential_on_grid_returns_potential(
    single_charge_system: ChargeSystem,
    simple_grid: Grid2D,
) -> None:
    potential = potential_on_grid(
        x=simple_grid.x,
        y=simple_grid.y,
        charge_system=single_charge_system,
        epsilon_r=1.0,
        softening_length=1.0e-6,
    )

    assert isinstance(potential, Potential)
    assert potential.shape == simple_grid.shape
    assert np.all(np.isfinite(potential.values))
"""
Tests for electric field domain model and physics functions.
"""

from __future__ import annotations

import numpy as np
import pytest

from electrostatic_field_visualizer.config.constants import COULOMB_CONSTANT
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.field import ElectricField
from electrostatic_field_visualizer.numerics.grid import Grid2D
from electrostatic_field_visualizer.physics.electrostatics import (
    electric_field_at_point,
    electric_field_on_grid,
)


def test_electric_field_object_creation(sample_arrays: tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    x, y, values = sample_arrays

    field = ElectricField(
        x=x,
        y=y,
        ex=values,
        ey=2.0 * values,
    )

    assert field.shape == values.shape
    assert np.allclose(field.magnitude, np.hypot(values, 2.0 * values))


def test_electric_field_rejects_shape_mismatch() -> None:
    x = np.zeros((2, 2))
    y = np.zeros((2, 2))
    ex = np.zeros((2, 2))
    ey = np.zeros((3, 3))

    with pytest.raises(ValueError):
        ElectricField(x=x, y=y, ex=ex, ey=ey)


def test_electric_field_normalized(sample_arrays: tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    x, y, values = sample_arrays

    field = ElectricField(
        x=x,
        y=y,
        ex=np.ones_like(values),
        ey=np.zeros_like(values),
    )

    normalized = field.normalized()

    assert np.allclose(normalized.ex, 1.0)
    assert np.allclose(normalized.ey, 0.0)


def test_electric_field_clipped(sample_arrays: tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    x, y, values = sample_arrays

    field = ElectricField(
        x=x,
        y=y,
        ex=10.0 * np.ones_like(values),
        ey=np.zeros_like(values),
    )

    clipped = field.clipped(max_magnitude=2.0)

    assert np.max(clipped.magnitude) <= 2.0 + 1.0e-12


def test_electric_field_at_unit_distance_for_single_charge(
    single_charge_system: ChargeSystem,
) -> None:
    ex, ey = electric_field_at_point(
        x=1.0,
        y=0.0,
        charge_system=single_charge_system,
        epsilon_r=1.0,
        softening_length=0.0,
    )

    expected_ex = COULOMB_CONSTANT * 1.0e-9

    assert ex == pytest.approx(expected_ex)
    assert ey == pytest.approx(0.0)


def test_electric_field_on_grid_returns_field(
    single_charge_system: ChargeSystem,
    simple_grid: Grid2D,
) -> None:
    field = electric_field_on_grid(
        x=simple_grid.x,
        y=simple_grid.y,
        charge_system=single_charge_system,
        epsilon_r=1.0,
        softening_length=1.0e-6,
    )

    assert isinstance(field, ElectricField)
    assert field.shape == simple_grid.shape
    assert np.all(np.isfinite(field.ex))
    assert np.all(np.isfinite(field.ey))

def test_electric_field_clipped_does_not_warn_for_zero_vectors(
    sample_arrays: tuple[np.ndarray, np.ndarray, np.ndarray],
) -> None:
    x, y, values = sample_arrays

    field = ElectricField(
        x=x,
        y=y,
        ex=np.zeros_like(values),
        ey=np.zeros_like(values),
    )

    clipped = field.clipped(max_magnitude=2.0)

    assert np.allclose(clipped.ex, 0.0)
    assert np.allclose(clipped.ey, 0.0)
    assert np.allclose(clipped.magnitude, 0.0)
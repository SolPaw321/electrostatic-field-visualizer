"""
Tests for numerical differentiation and regularization utilities.
"""

from __future__ import annotations

import numpy as np
import pytest

from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.numerics.differentiation import (
    curl_z_2d,
    divergence_2d,
    electric_field_from_potential,
    gradient_2d,
    laplacian_2d,
)
from electrostatic_field_visualizer.numerics.grid import Grid2D
from electrostatic_field_visualizer.numerics.regularization import (
    apply_mask,
    clip_array_abs,
    normalize_vectors,
    replace_non_finite,
    softened_radius,
    softened_radius_squared,
)


def test_gradient_2d_linear_function(sample_arrays: tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    x, y, values = sample_arrays

    df_dx, df_dy = gradient_2d(values=values, x=x, y=y)

    assert np.allclose(df_dx, 1.0)
    assert np.allclose(df_dy, 2.0)


def test_electric_field_from_linear_potential(simple_grid: Grid2D) -> None:
    potential = Potential(
        x=simple_grid.x,
        y=simple_grid.y,
        values=simple_grid.x,
    )

    field = electric_field_from_potential(potential)

    assert np.allclose(field.ex, -1.0)
    assert np.allclose(field.ey, 0.0)


def test_divergence_and_curl_of_constant_field(simple_grid: Grid2D) -> None:
    from electrostatic_field_visualizer.domain.field import ElectricField

    field = ElectricField(
        x=simple_grid.x,
        y=simple_grid.y,
        ex=np.ones_like(simple_grid.x),
        ey=np.zeros_like(simple_grid.y),
    )

    divergence = divergence_2d(field)
    curl = curl_z_2d(field)

    assert np.allclose(divergence, 0.0)
    assert np.allclose(curl, 0.0)


def test_laplacian_of_quadratic_function(simple_grid: Grid2D) -> None:
    values = simple_grid.x**2 + simple_grid.y**2

    laplacian = laplacian_2d(
        values=values,
        x=simple_grid.x,
        y=simple_grid.y,
    )

    assert np.allclose(laplacian[1:-1, 1:-1], 4.0, atol=1.0e-10)


def test_softened_radius_functions() -> None:
    assert softened_radius_squared(3.0, 4.0, 0.0) == pytest.approx(25.0)
    assert softened_radius(3.0, 4.0, 0.0) == pytest.approx(5.0)


def test_clip_array_abs() -> None:
    values = np.array([-10.0, -1.0, 0.0, 1.0, 10.0])

    clipped = clip_array_abs(values, max_abs_value=2.0)

    assert np.allclose(clipped, [-2.0, -1.0, 0.0, 1.0, 2.0])


def test_replace_non_finite() -> None:
    values = np.array([1.0, np.nan, np.inf, -np.inf])

    replaced = replace_non_finite(values, replacement=0.0)

    assert np.allclose(replaced, [1.0, 0.0, 0.0, 0.0])


def test_apply_mask() -> None:
    values = np.array([[1.0, 2.0], [3.0, 4.0]])
    mask = np.array([[True, False], [False, True]])

    result = apply_mask(values, mask, fill_value=-1.0)

    assert np.allclose(result, [[-1.0, 2.0], [3.0, -1.0]])


def test_normalize_vectors() -> None:
    ex = np.array([3.0, 0.0])
    ey = np.array([4.0, 0.0])

    ex_norm, ey_norm = normalize_vectors(ex, ey)

    assert np.allclose(ex_norm, [0.6, 0.0])
    assert np.allclose(ey_norm, [0.8, 0.0])
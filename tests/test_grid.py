"""
Tests for numerical grid utilities.
"""

from __future__ import annotations

import pytest

from electrostatic_field_visualizer.config.settings import AxisLimits, GridSettings
from electrostatic_field_visualizer.numerics.grid import (
    Grid2D,
    create_grid,
    create_grid_from_settings,
    grid_spacing,
)


def test_create_grid() -> None:
    grid = create_grid(
        x_min=-1.0,
        x_max=1.0,
        y_min=-2.0,
        y_max=2.0,
        points_x=5,
        points_y=9,
    )

    assert isinstance(grid, Grid2D)
    assert grid.shape == (9, 5)
    assert grid.points_x == 5
    assert grid.points_y == 9
    assert grid.x_min == pytest.approx(-1.0)
    assert grid.x_max == pytest.approx(1.0)
    assert grid.y_min == pytest.approx(-2.0)
    assert grid.y_max == pytest.approx(2.0)


def test_create_grid_from_settings() -> None:
    axis_limits = AxisLimits(
        x_min=-3.0,
        x_max=3.0,
        y_min=-4.0,
        y_max=4.0,
    )
    grid_settings = GridSettings(
        points_x=7,
        points_y=9,
    )

    grid = create_grid_from_settings(
        axis_limits=axis_limits,
        grid_settings=grid_settings,
    )

    assert grid.shape == (9, 7)
    assert grid.x_min == pytest.approx(-3.0)
    assert grid.x_max == pytest.approx(3.0)
    assert grid.y_min == pytest.approx(-4.0)
    assert grid.y_max == pytest.approx(4.0)


def test_grid_spacing(simple_grid: Grid2D) -> None:
    dx, dy = grid_spacing(simple_grid.x, simple_grid.y)

    assert dx == pytest.approx(simple_grid.dx)
    assert dy == pytest.approx(simple_grid.dy)


def test_invalid_grid_limits_raise_error() -> None:
    with pytest.raises(ValueError):
        create_grid(
            x_min=1.0,
            x_max=1.0,
            y_min=-1.0,
            y_max=1.0,
            points_x=5,
            points_y=5,
        )


def test_invalid_grid_points_raise_error() -> None:
    with pytest.raises(ValueError):
        create_grid(
            x_min=-1.0,
            x_max=1.0,
            y_min=-1.0,
            y_max=1.0,
            points_x=1,
            points_y=5,
        )
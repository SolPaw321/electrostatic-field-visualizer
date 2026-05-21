"""
Numerical grid utilities.

This module creates and validates two-dimensional Cartesian grids used for
potential and electric field computations.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from electrostatic_field_visualizer.config.settings import AxisLimits, GridSettings

FloatArray = NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class Grid2D:
    """
    Two-dimensional Cartesian numerical grid.

    The grid is represented by two arrays of identical shape:

        x[i, j] - x coordinate of point (i, j)
        y[i, j] - y coordinate of point (i, j)
    """

    x: FloatArray
    y: FloatArray

    def __post_init__(self) -> None:
        x = np.asarray(self.x, dtype=np.float64)
        y = np.asarray(self.y, dtype=np.float64)

        if x.shape != y.shape:
            raise ValueError(f"x and y must have the same shape. Got {x.shape} and {y.shape}.")

        if x.ndim != 2:
            raise ValueError("Grid arrays must be two-dimensional.")

        if x.shape[0] < 2 or x.shape[1] < 2:
            raise ValueError("Grid must contain at least 2 points in each direction.")

        object.__setattr__(self, "x", x)
        object.__setattr__(self, "y", y)

    @property
    def shape(self) -> tuple[int, int]:
        return self.x.shape

    @property
    def points_y(self) -> int:
        return self.x.shape[0]

    @property
    def points_x(self) -> int:
        return self.x.shape[1]

    @property
    def x_values(self) -> FloatArray:
        """
        Return one-dimensional x coordinates.
        """

        return self.x[0, :]

    @property
    def y_values(self) -> FloatArray:
        """
        Return one-dimensional y coordinates.
        """

        return self.y[:, 0]

    @property
    def dx(self) -> float:
        return _mean_spacing(self.x_values, "x")

    @property
    def dy(self) -> float:
        return _mean_spacing(self.y_values, "y")

    @property
    def x_min(self) -> float:
        return float(np.nanmin(self.x))

    @property
    def x_max(self) -> float:
        return float(np.nanmax(self.x))

    @property
    def y_min(self) -> float:
        return float(np.nanmin(self.y))

    @property
    def y_max(self) -> float:
        return float(np.nanmax(self.y))

    @property
    def bounds(self) -> tuple[float, float, float, float]:
        """
        Return bounds as ``(x_min, x_max, y_min, y_max)``.
        """

        return self.x_min, self.x_max, self.y_min, self.y_max

    @classmethod
    def from_limits(
        cls,
        x_min: float,
        x_max: float,
        y_min: float,
        y_max: float,
        points_x: int,
        points_y: int,
    ) -> Grid2D:
        return create_grid(
            x_min=x_min,
            x_max=x_max,
            y_min=y_min,
            y_max=y_max,
            points_x=points_x,
            points_y=points_y,
        )

    @classmethod
    def from_settings(
        cls,
        axis_limits: AxisLimits,
        grid_settings: GridSettings,
    ) -> Grid2D:
        return create_grid_from_settings(axis_limits=axis_limits, grid_settings=grid_settings)


def create_grid(
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    points_x: int,
    points_y: int,
) -> Grid2D:
    """
    Create a two-dimensional Cartesian grid.
    """

    if x_min >= x_max:
        raise ValueError("x_min must be smaller than x_max.")

    if y_min >= y_max:
        raise ValueError("y_min must be smaller than y_max.")

    if points_x < 2:
        raise ValueError("points_x must be at least 2.")

    if points_y < 2:
        raise ValueError("points_y must be at least 2.")

    x_values = np.linspace(x_min, x_max, points_x, dtype=np.float64)
    y_values = np.linspace(y_min, y_max, points_y, dtype=np.float64)

    x, y = np.meshgrid(x_values, y_values, indexing="xy")

    return Grid2D(x=x, y=y)


def create_grid_from_settings(
    axis_limits: AxisLimits,
    grid_settings: GridSettings,
) -> Grid2D:
    """
    Create a grid from application settings.
    """

    if not isinstance(axis_limits, AxisLimits):
        raise TypeError("axis_limits must be an instance of AxisLimits.")

    if not isinstance(grid_settings, GridSettings):
        raise TypeError("grid_settings must be an instance of GridSettings.")

    return create_grid(
        x_min=axis_limits.x_min,
        x_max=axis_limits.x_max,
        y_min=axis_limits.y_min,
        y_max=axis_limits.y_max,
        points_x=grid_settings.points_x,
        points_y=grid_settings.points_y,
    )


def grid_spacing(x: FloatArray, y: FloatArray) -> tuple[float, float]:
    """
    Return average grid spacing ``(dx, dy)`` for two grid arrays.
    """

    grid = Grid2D(x=x, y=y)
    return grid.dx, grid.dy


def _mean_spacing(values: FloatArray, axis_name: str) -> float:
    diffs = np.diff(values)

    if diffs.size == 0:
        raise ValueError(f"Cannot determine spacing for {axis_name} axis.")

    if np.any(diffs <= 0.0):
        raise ValueError(f"{axis_name} coordinates must be strictly increasing.")

    return float(np.mean(diffs))
"""
Numerical differentiation utilities.

This module contains operations such as gradient, divergence, curl and
Laplacian on a regular two-dimensional grid.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from electrostatic_field_visualizer.domain.field import ElectricField
from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.numerics.grid import Grid2D

FloatArray = NDArray[np.float64]


def gradient_2d(
    values: FloatArray,
    x: FloatArray,
    y: FloatArray,
) -> tuple[FloatArray, FloatArray]:
    """
    Compute numerical gradient of scalar values on a regular 2D grid.

    Returns
    -------
    tuple[FloatArray, FloatArray]
        Gradient components:

            df/dx, df/dy
    """

    values_array = np.asarray(values, dtype=np.float64)
    grid = Grid2D(x=x, y=y)

    if values_array.shape != grid.shape:
        raise ValueError(
            f"values must have shape {grid.shape}. "
            f"Got {values_array.shape}."
        )

    edge_order = 2 if min(values_array.shape) >= 3 else 1

    df_dy, df_dx = np.gradient(
        values_array,
        grid.dy,
        grid.dx,
        edge_order=edge_order,
    )

    return df_dx, df_dy


def electric_field_from_potential(potential: Potential) -> ElectricField:
    """
    Compute electric field from electric potential.

    Formula
    -------
    E = -grad(V)
    """

    if not isinstance(potential, Potential):
        raise TypeError("potential must be an instance of Potential.")

    dv_dx, dv_dy = gradient_2d(
        values=potential.values,
        x=potential.x,
        y=potential.y,
    )

    return ElectricField(
        x=potential.x,
        y=potential.y,
        ex=-dv_dx,
        ey=-dv_dy,
    )


def divergence_2d(field: ElectricField) -> FloatArray:
    """
    Compute numerical divergence of a two-dimensional vector field.

    Formula
    -------
    div(E) = dEx/dx + dEy/dy
    """

    if not isinstance(field, ElectricField):
        raise TypeError("field must be an instance of ElectricField.")

    dex_dx, _ = gradient_2d(
        values=field.ex,
        x=field.x,
        y=field.y,
    )

    _, dey_dy = gradient_2d(
        values=field.ey,
        x=field.x,
        y=field.y,
    )

    return dex_dx + dey_dy


def curl_z_2d(field: ElectricField) -> FloatArray:
    """
    Compute z component of the curl of a two-dimensional vector field.

    Formula
    -------
    curl_z(E) = dEy/dx - dEx/dy
    """

    if not isinstance(field, ElectricField):
        raise TypeError("field must be an instance of ElectricField.")

    dey_dx, _ = gradient_2d(
        values=field.ey,
        x=field.x,
        y=field.y,
    )

    _, dex_dy = gradient_2d(
        values=field.ex,
        x=field.x,
        y=field.y,
    )

    return dey_dx - dex_dy


def laplacian_2d(
    values: FloatArray,
    x: FloatArray,
    y: FloatArray,
) -> FloatArray:
    """
    Compute numerical Laplacian of scalar values on a regular 2D grid.

    Formula
    -------
    laplacian(f) = d2f/dx2 + d2f/dy2
    """

    df_dx, df_dy = gradient_2d(
        values=values,
        x=x,
        y=y,
    )

    d2f_dx2, _ = gradient_2d(
        values=df_dx,
        x=x,
        y=y,
    )

    _, d2f_dy2 = gradient_2d(
        values=df_dy,
        x=x,
        y=y,
    )

    return d2f_dx2 + d2f_dy2


def laplacian_of_potential(potential: Potential) -> FloatArray:
    """
    Compute numerical Laplacian of electric potential.
    """

    if not isinstance(potential, Potential):
        raise TypeError("potential must be an instance of Potential.")

    return laplacian_2d(
        values=potential.values,
        x=potential.x,
        y=potential.y,
    )
"""
Numerical regularization helpers.

Point charges create singularities for r -> 0. This module contains small,
reusable utilities that keep numerical calculations stable near such points.
"""

from __future__ import annotations

from math import isfinite

import numpy as np
from numpy.typing import NDArray

from electrostatic_field_visualizer.domain.charge_system import ChargeSystem

FloatArray = NDArray[np.float64]
BoolArray = NDArray[np.bool_]


def softened_radius_squared(
    dx: FloatArray | float,
    dy: FloatArray | float,
    softening_length: float,
) -> FloatArray | float:
    """
    Return softened squared distance.

    Formula
    -------
    r_soft^2 = dx^2 + dy^2 + s^2
    """

    validate_softening_length(softening_length)
    return dx * dx + dy * dy + softening_length * softening_length


def softened_radius(
    dx: FloatArray | float,
    dy: FloatArray | float,
    softening_length: float,
) -> FloatArray | float:
    """
    Return softened distance.
    """

    return np.sqrt(
        softened_radius_squared(
            dx=dx,
            dy=dy,
            softening_length=softening_length,
        )
    )


def clip_array_abs(
    values: FloatArray,
    max_abs_value: float,
) -> FloatArray:
    """
    Clip array values to interval [-max_abs_value, max_abs_value].
    """

    validate_positive_number(max_abs_value, "max_abs_value")
    values_array = np.asarray(values, dtype=np.float64)

    return np.clip(values_array, -max_abs_value, max_abs_value)


def replace_non_finite(
    values: FloatArray,
    replacement: float = 0.0,
) -> FloatArray:
    """
    Replace NaN and infinite values with a selected finite value.
    """

    validate_finite_number(replacement, "replacement")

    values_array = np.asarray(values, dtype=np.float64)

    return np.where(np.isfinite(values_array), values_array, replacement)


def mask_points_near_charges(
    x: FloatArray,
    y: FloatArray,
    charge_system: ChargeSystem,
    distance: float,
) -> BoolArray:
    """
    Return mask of grid points closer than ``distance`` to any source charge.
    """

    validate_positive_number(distance, "distance")

    if not isinstance(charge_system, ChargeSystem):
        raise TypeError("charge_system must be an instance of ChargeSystem.")

    x_array = np.asarray(x, dtype=np.float64)
    y_array = np.asarray(y, dtype=np.float64)

    if x_array.shape != y_array.shape:
        raise ValueError(
            f"x and y must have the same shape. "
            f"Got {x_array.shape} and {y_array.shape}."
        )

    mask = np.zeros_like(x_array, dtype=bool)
    distance_squared = distance * distance

    for charge in charge_system:
        dx = x_array - charge.x
        dy = y_array - charge.y
        mask |= dx * dx + dy * dy <= distance_squared

    return mask


def apply_mask(
    values: FloatArray,
    mask: BoolArray,
    fill_value: float = np.nan,
) -> FloatArray:
    """
    Return a copy of ``values`` with masked points replaced by ``fill_value``.
    """

    values_array = np.asarray(values, dtype=np.float64)
    mask_array = np.asarray(mask, dtype=bool)

    if values_array.shape != mask_array.shape:
        raise ValueError(
            f"values and mask must have the same shape. "
            f"Got {values_array.shape} and {mask_array.shape}."
        )

    result = values_array.copy()
    result[mask_array] = fill_value

    return result


def limit_vector_magnitude(
    ex: FloatArray,
    ey: FloatArray,
    max_magnitude: float,
) -> tuple[FloatArray, FloatArray]:
    """
    Limit vector magnitude without changing vector direction.
    """

    validate_positive_number(max_magnitude, "max_magnitude")

    ex_array = np.asarray(ex, dtype=np.float64)
    ey_array = np.asarray(ey, dtype=np.float64)

    if ex_array.shape != ey_array.shape:
        raise ValueError(
            f"ex and ey must have the same shape. "
            f"Got {ex_array.shape} and {ey_array.shape}."
        )

    magnitude = np.hypot(ex_array, ey_array)

    with np.errstate(divide="ignore", invalid="ignore"):
        scale = np.where(
            magnitude > max_magnitude,
            max_magnitude / magnitude,
            1.0,
        )

    scale = np.where(np.isfinite(scale), scale, 0.0)

    return ex_array * scale, ey_array * scale


def normalize_vectors(
    ex: FloatArray,
    ey: FloatArray,
    eps: float = 1.0e-30,
) -> tuple[FloatArray, FloatArray]:
    """
    Normalize vector field. Zero vectors remain zero.
    """

    validate_positive_number(eps, "eps")

    ex_array = np.asarray(ex, dtype=np.float64)
    ey_array = np.asarray(ey, dtype=np.float64)

    if ex_array.shape != ey_array.shape:
        raise ValueError(
            f"ex and ey must have the same shape. "
            f"Got {ex_array.shape} and {ey_array.shape}."
        )

    magnitude = np.hypot(ex_array, ey_array)
    denominator = np.where(magnitude > eps, magnitude, 1.0)

    ex_normalized = np.where(magnitude > eps, ex_array / denominator, 0.0)
    ey_normalized = np.where(magnitude > eps, ey_array / denominator, 0.0)

    return ex_normalized, ey_normalized


def validate_softening_length(softening_length: float) -> None:
    """
    Validate numerical softening length.
    """

    validate_finite_number(softening_length, "softening_length")

    if softening_length < 0.0:
        raise ValueError("softening_length cannot be negative.")


def validate_positive_number(value: float, name: str) -> None:
    """
    Validate positive finite number.
    """

    validate_finite_number(value, name)

    if value <= 0.0:
        raise ValueError(f"{name} must be positive.")


def validate_finite_number(value: float, name: str) -> None:
    """
    Validate finite number.
    """

    if not isfinite(value):
        raise ValueError(f"{name} must be a finite number.")
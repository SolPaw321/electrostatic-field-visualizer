"""
General mathematical utilities.

This module contains small reusable mathematical helpers that are not specific
enough to belong to the physics layer.
"""

from __future__ import annotations

from math import atan2, cos, hypot, isfinite, sin, sqrt
from typing import TypeAlias

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
Point2D: TypeAlias = tuple[float, float]
Vector2D: TypeAlias = tuple[float, float]


def distance_2d(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
) -> float:
    """
    Return Euclidean distance between two points.
    """

    return hypot(x2 - x1, y2 - y1)


def squared_distance_2d(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
) -> float:
    """
    Return squared Euclidean distance between two points.
    """

    dx = x2 - x1
    dy = y2 - y1

    return dx * dx + dy * dy


def vector_length(x: float, y: float) -> float:
    """
    Return length of a 2D vector.
    """

    return hypot(x, y)


def vector_length_squared(x: float, y: float) -> float:
    """
    Return squared length of a 2D vector.
    """

    return x * x + y * y


def normalize_vector(
    x: float,
    y: float,
    eps: float = 1.0e-30,
) -> Vector2D:
    """
    Normalize a 2D vector.

    Zero vector remains zero.
    """

    if eps <= 0.0:
        raise ValueError("eps must be positive.")

    length = vector_length(x, y)

    if length <= eps:
        return 0.0, 0.0

    return x / length, y / length


def dot_product(
    ax: float,
    ay: float,
    bx: float,
    by: float,
) -> float:
    """
    Return 2D dot product.
    """

    return ax * bx + ay * by


def cross_product_z(
    ax: float,
    ay: float,
    bx: float,
    by: float,
) -> float:
    """
    Return z component of 2D cross product.
    """

    return ax * by - ay * bx


def angle_of_vector(x: float, y: float) -> float:
    """
    Return vector angle in radians.
    """

    return atan2(y, x)


def rotate_vector(
    x: float,
    y: float,
    angle: float,
) -> Vector2D:
    """
    Rotate vector by angle expressed in radians.
    """

    c = cos(angle)
    s = sin(angle)

    return c * x - s * y, s * x + c * y


def clamp(
    value: float,
    minimum: float,
    maximum: float,
) -> float:
    """
    Clamp value to interval [minimum, maximum].
    """

    if minimum > maximum:
        raise ValueError("minimum cannot be greater than maximum.")

    return max(minimum, min(maximum, value))


def safe_sqrt(value: float, eps: float = 0.0) -> float:
    """
    Return square root with small numerical protection.

    If value is slightly negative because of numerical noise and its absolute
    value is not larger than eps, zero is used.
    """

    if eps < 0.0:
        raise ValueError("eps cannot be negative.")

    if value < 0.0:
        if abs(value) <= eps:
            value = 0.0
        else:
            raise ValueError("Cannot compute square root of a negative value.")

    return sqrt(value)


def is_close_to_zero(value: float, eps: float = 1.0e-12) -> bool:
    """
    Return True if value is close to zero.
    """

    if eps < 0.0:
        raise ValueError("eps cannot be negative.")

    return abs(value) <= eps


def replace_non_finite_scalar(value: float, replacement: float = 0.0) -> float:
    """
    Replace NaN or infinite scalar with selected finite value.
    """

    if not isfinite(replacement):
        raise ValueError("replacement must be finite.")

    if not isfinite(value):
        return replacement

    return value


def magnitude_array(
    x: FloatArray,
    y: FloatArray,
) -> FloatArray:
    """
    Return magnitude of vector arrays.
    """

    x_array = np.asarray(x, dtype=np.float64)
    y_array = np.asarray(y, dtype=np.float64)

    if x_array.shape != y_array.shape:
        raise ValueError(f"x and y must have the same shape. Got {x_array.shape} and {y_array.shape}.")

    return np.hypot(x_array, y_array)


def normalize_arrays(
    x: FloatArray,
    y: FloatArray,
    eps: float = 1.0e-30,
) -> tuple[FloatArray, FloatArray]:
    """
    Normalize two vector-component arrays.

    Zero vectors remain zero.
    """

    if eps <= 0.0:
        raise ValueError("eps must be positive.")

    x_array = np.asarray(x, dtype=np.float64)
    y_array = np.asarray(y, dtype=np.float64)

    if x_array.shape != y_array.shape:
        raise ValueError(f"x and y must have the same shape. Got {x_array.shape} and {y_array.shape}.")

    magnitude = np.hypot(x_array, y_array)
    denominator = np.where(magnitude > eps, magnitude, 1.0)

    x_normalized = np.where(magnitude > eps, x_array / denominator, 0.0)
    y_normalized = np.where(magnitude > eps, y_array / denominator, 0.0)

    return x_normalized, y_normalized


def clip_abs_array(
    values: FloatArray,
    max_abs_value: float,
) -> FloatArray:
    """
    Clip array values to interval [-max_abs_value, max_abs_value].
    """

    if max_abs_value <= 0.0:
        raise ValueError("max_abs_value must be positive.")

    values_array = np.asarray(values, dtype=np.float64)

    return np.clip(values_array, -max_abs_value, max_abs_value)


def finite_min_max(values: FloatArray) -> tuple[float, float]:
    """
    Return min and max of finite array values.
    """

    values_array = np.asarray(values, dtype=np.float64)
    finite_values = values_array[np.isfinite(values_array)]

    if finite_values.size == 0:
        raise ValueError("Array does not contain finite values.")

    return float(np.min(finite_values)), float(np.max(finite_values))
"""
Validation utilities.

This module contains reusable validation helpers used across the project.

The functions here intentionally remain independent from GUI, Matplotlib and
domain-specific implementation details whenever possible.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from math import isfinite
from pathlib import Path
from typing import Any, TypeGuard

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def is_finite_number(value: object) -> TypeGuard[int | float]:
    """
    Return True if value is a finite int or float.

    Booleans are rejected because bool is a subclass of int in Python.
    """

    if isinstance(value, bool):
        return False

    return isinstance(value, int | float) and isfinite(value)


def require_finite_number(value: object, name: str) -> float:
    """
    Return value as float if it is finite.

    Raises
    ------
    TypeError
        If value is not a number.

    ValueError
        If value is NaN or infinite.
    """

    if isinstance(value, bool) or not isinstance(value, int | float):
        raise TypeError(f"{name} must be a finite number.")

    result = float(value)

    if not isfinite(result):
        raise ValueError(f"{name} must be a finite number.")

    return result


def require_positive_number(value: object, name: str) -> float:
    """
    Return value as float if it is finite and positive.
    """

    result = require_finite_number(value, name)

    if result <= 0.0:
        raise ValueError(f"{name} must be positive.")

    return result


def require_non_negative_number(value: object, name: str) -> float:
    """
    Return value as float if it is finite and non-negative.
    """

    result = require_finite_number(value, name)

    if result < 0.0:
        raise ValueError(f"{name} cannot be negative.")

    return result


def require_integer(value: object, name: str) -> int:
    """
    Return value as int if it is an integer.

    Booleans are rejected.
    """

    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer.")

    return value


def require_positive_integer(value: object, name: str) -> int:
    """
    Return value as int if it is positive.
    """

    result = require_integer(value, name)

    if result <= 0:
        raise ValueError(f"{name} must be positive.")

    return result


def require_integer_at_least(value: object, name: str, minimum: int) -> int:
    """
    Return value as int if it is greater than or equal to minimum.
    """

    result = require_integer(value, name)

    if result < minimum:
        raise ValueError(f"{name} must be greater than or equal to {minimum}.")

    return result


def require_range(
    value: object,
    name: str,
    minimum: float | None = None,
    maximum: float | None = None,
    include_minimum: bool = True,
    include_maximum: bool = True,
) -> float:
    """
    Validate that a finite number belongs to a selected range.
    """

    result = require_finite_number(value, name)

    if minimum is not None:
        if include_minimum:
            if result < minimum:
                raise ValueError(f"{name} must be greater than or equal to {minimum}.")
        else:
            if result <= minimum:
                raise ValueError(f"{name} must be greater than {minimum}.")

    if maximum is not None:
        if include_maximum:
            if result > maximum:
                raise ValueError(f"{name} must be smaller than or equal to {maximum}.")
        else:
            if result >= maximum:
                raise ValueError(f"{name} must be smaller than {maximum}.")

    return result


def require_axis_limits(
    x_min: object,
    x_max: object,
    y_min: object,
    y_max: object,
) -> tuple[float, float, float, float]:
    """
    Validate axis limits and return them as floats.
    """

    selected_x_min = require_finite_number(x_min, "x_min")
    selected_x_max = require_finite_number(x_max, "x_max")
    selected_y_min = require_finite_number(y_min, "y_min")
    selected_y_max = require_finite_number(y_max, "y_max")

    if selected_x_min >= selected_x_max:
        raise ValueError("x_min must be smaller than x_max.")

    if selected_y_min >= selected_y_max:
        raise ValueError("y_min must be smaller than y_max.")

    return selected_x_min, selected_x_max, selected_y_min, selected_y_max


def require_same_shape(
    *arrays: object,
    names: Sequence[str] | None = None,
) -> tuple[FloatArray, ...]:
    """
    Convert arrays to float arrays and validate that all have the same shape.
    """

    if not arrays:
        raise ValueError("At least one array is required.")

    converted = tuple(np.asarray(array, dtype=np.float64) for array in arrays)
    shapes = {array.shape for array in converted}

    if len(shapes) != 1:
        if names is None:
            raise ValueError(f"Arrays must have the same shape. Got shapes: {shapes}.")

        named_shapes = {
            name: array.shape
            for name, array in zip(names, converted, strict=False)
        }
        raise ValueError(f"Arrays must have the same shape. Got: {named_shapes}.")

    return converted


def require_2d_array(value: object, name: str) -> FloatArray:
    """
    Convert value to a two-dimensional float array.
    """

    array = np.asarray(value, dtype=np.float64)

    if array.ndim != 2:
        raise ValueError(f"{name} must be a two-dimensional array.")

    return array


def require_1d_array(value: object, name: str) -> FloatArray:
    """
    Convert value to a one-dimensional float array.
    """

    array = np.asarray(value, dtype=np.float64)

    if array.ndim != 1:
        raise ValueError(f"{name} must be a one-dimensional array.")

    return array


def require_non_empty_sequence(value: object, name: str) -> Sequence[Any]:
    """
    Validate that value is a non-empty sequence.

    Strings and bytes are rejected because they are usually not intended as
    numerical or object sequences in this project.
    """

    if isinstance(value, str | bytes) or not isinstance(value, Sequence):
        raise TypeError(f"{name} must be a non-empty sequence.")

    if len(value) == 0:
        raise ValueError(f"{name} cannot be empty.")

    return value


def require_mapping(value: object, name: str) -> Mapping[str, Any]:
    """
    Validate that value is a mapping.
    """

    if not isinstance(value, Mapping):
        raise TypeError(f"{name} must be a mapping.")

    return value


def require_key(mapping: Mapping[str, Any], key: str) -> Any:
    """
    Return required mapping value.
    """

    if key not in mapping:
        raise KeyError(f"Missing required key: {key!r}.")

    return mapping[key]


def require_instance[T](value: object, expected_type: type[T], name: str) -> T:
    """
    Validate object type and return the object with narrowed type.
    """

    if not isinstance(value, expected_type):
        raise TypeError(f"{name} must be an instance of {expected_type.__name__}.")

    return value


def require_optional_instance[T](
    value: object,
    expected_type: type[T],
    name: str,
) -> T | None:
    """
    Validate optional object type.
    """

    if value is None:
        return None

    return require_instance(value, expected_type, name)


def require_path(value: str | Path, name: str = "path") -> Path:
    """
    Convert value to pathlib.Path.
    """

    if not isinstance(value, str | Path):
        raise TypeError(f"{name} must be a string or pathlib.Path.")

    return Path(value)


def require_file_exists(value: str | Path, name: str = "path") -> Path:
    """
    Validate that path points to an existing file.
    """

    path = require_path(value, name)

    if not path.exists():
        raise FileNotFoundError(f"File does not exist: {path}")

    if not path.is_file():
        raise IsADirectoryError(f"Path is not a file: {path}")

    return path


def require_directory(value: str | Path, name: str = "path") -> Path:
    """
    Validate that path points to an existing directory.
    """

    path = require_path(value, name)

    if not path.exists():
        raise FileNotFoundError(f"Directory does not exist: {path}")

    if not path.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {path}")

    return path


def ensure_parent_directory(path: str | Path) -> Path:
    """
    Ensure that parent directory of path exists.
    """

    selected_path = require_path(path)
    selected_path.parent.mkdir(parents=True, exist_ok=True)
    return selected_path


def all_finite(values: Iterable[object]) -> bool:
    """
    Return True if all values are finite numbers.
    """

    return all(is_finite_number(value) for value in values)
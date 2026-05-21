"""
Domain model for electric potential data.

This module stores computed potential values on a grid.
It does not define how these values are computed.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class Potential:
    """
    Electric potential sampled on a two-dimensional grid.

    Parameters
    ----------
    x:
        X coordinates of the grid.

    y:
        Y coordinates of the grid.

    values:
        Electric potential values expressed in volts [V].
    """

    x: FloatArray
    y: FloatArray
    values: FloatArray

    def __post_init__(self) -> None:
        x = np.asarray(self.x, dtype=np.float64)
        y = np.asarray(self.y, dtype=np.float64)
        values = np.asarray(self.values, dtype=np.float64)

        _validate_same_shape(x, y, values)

        object.__setattr__(self, "x", x)
        object.__setattr__(self, "y", y)
        object.__setattr__(self, "values", values)

    @property
    def shape(self) -> tuple[int, ...]:
        return self.values.shape

    @property
    def min_value(self) -> float:
        return float(np.nanmin(self.values))

    @property
    def max_value(self) -> float:
        return float(np.nanmax(self.values))

    def clipped(self, max_abs_value: float) -> Potential:
        """
        Return potential clipped to selected absolute maximum value.
        """

        if max_abs_value <= 0.0:
            raise ValueError("max_abs_value must be positive.")

        return Potential(
            x=self.x,
            y=self.y,
            values=np.clip(self.values, -max_abs_value, max_abs_value),
        )


def _validate_same_shape(*arrays: FloatArray) -> None:
    shapes = {array.shape for array in arrays}

    if len(shapes) != 1:
        raise ValueError(f"All arrays must have the same shape. Got shapes: {shapes}.")
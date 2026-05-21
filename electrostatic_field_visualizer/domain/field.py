"""
Domain model for electric field data.

This module stores computed electric field values on a grid.
It does not define how these values are computed.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class ElectricField:
    """
    Electric field sampled on a two-dimensional grid.

    Parameters
    ----------
    x:
        X coordinates of the grid.

    y:
        Y coordinates of the grid.

    ex:
        X component of electric field [N/C].

    ey:
        Y component of electric field [N/C].
    """

    x: FloatArray
    y: FloatArray
    ex: FloatArray
    ey: FloatArray

    def __post_init__(self) -> None:
        x = np.asarray(self.x, dtype=np.float64)
        y = np.asarray(self.y, dtype=np.float64)
        ex = np.asarray(self.ex, dtype=np.float64)
        ey = np.asarray(self.ey, dtype=np.float64)

        _validate_same_shape(x, y, ex, ey)

        object.__setattr__(self, "x", x)
        object.__setattr__(self, "y", y)
        object.__setattr__(self, "ex", ex)
        object.__setattr__(self, "ey", ey)

    @property
    def shape(self) -> tuple[int, ...]:
        return self.ex.shape

    @property
    def magnitude(self) -> FloatArray:
        """
        Return electric field magnitude.
        """

        return np.hypot(self.ex, self.ey)

    def normalized(self, eps: float = 1.0e-30) -> ElectricField:
        """
        Return field with normalized vectors.

        Zero vectors remain zero.
        """

        if eps <= 0.0:
            raise ValueError("eps must be positive.")

        magnitude = self.magnitude
        denominator = np.where(magnitude > eps, magnitude, 1.0)

        ex_norm = np.where(magnitude > eps, self.ex / denominator, 0.0)
        ey_norm = np.where(magnitude > eps, self.ey / denominator, 0.0)

        return ElectricField(x=self.x, y=self.y, ex=ex_norm, ey=ey_norm)

    def clipped(self, max_magnitude: float) -> ElectricField:
        """
        Return field with magnitude clipped to selected maximum value.

        Vector direction is preserved. Zero vectors remain zero.
        """

        if max_magnitude <= 0.0:
            raise ValueError("max_magnitude must be positive.")

        magnitude = self.magnitude

        scale = np.ones_like(magnitude, dtype=np.float64)
        mask = magnitude > max_magnitude

        scale[mask] = max_magnitude / magnitude[mask]

        return ElectricField(
            x=self.x,
            y=self.y,
            ex=self.ex * scale,
            ey=self.ey * scale,
        )


def _validate_same_shape(*arrays: FloatArray) -> None:
    shapes = {array.shape for array in arrays}

    if len(shapes) != 1:
        raise ValueError(f"All arrays must have the same shape. Got shapes: {shapes}.")
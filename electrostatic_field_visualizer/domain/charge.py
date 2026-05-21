"""
Domain model for a point electric charge.

This module contains only the data representation of a source charge.
It does not compute electric potential or electric field.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from math import hypot, isfinite


@dataclass(frozen=True, slots=True)
class Charge:
    """
    Point electric charge.

    Parameters
    ----------
    q:
        Electric charge value expressed in coulombs [C].

    x:
        X coordinate expressed in meters [m].

    y:
        Y coordinate expressed in meters [m].

    label:
        Optional human-readable charge label.
    """

    q: float
    x: float
    y: float
    label: str = ""

    def __post_init__(self) -> None:
        _validate_finite_number(self.q, "q")
        _validate_finite_number(self.x, "x")
        _validate_finite_number(self.y, "y")

    @property
    def position(self) -> tuple[float, float]:
        """
        Return charge position as a tuple.
        """

        return self.x, self.y

    @property
    def is_positive(self) -> bool:
        return self.q > 0.0

    @property
    def is_negative(self) -> bool:
        return self.q < 0.0

    @property
    def is_neutral(self) -> bool:
        return self.q == 0.0

    def distance_to_point(self, x: float, y: float) -> float:
        """
        Return Euclidean distance between this charge and a point.

        Coordinates are expressed in meters [m].
        """

        _validate_finite_number(x, "x")
        _validate_finite_number(y, "y")

        return hypot(x - self.x, y - self.y)

    def with_position(self, x: float, y: float) -> Charge:
        """
        Return a copy of this charge with a new position.
        """

        return replace(self, x=x, y=y)

    def with_value(self, q: float) -> Charge:
        """
        Return a copy of this charge with a new charge value.
        """

        return replace(self, q=q)

    def with_label(self, label: str) -> Charge:
        """
        Return a copy of this charge with a new label.
        """

        return replace(self, label=label)


def _validate_finite_number(value: float, name: str) -> None:
    if not isfinite(value):
        raise ValueError(f"{name} must be a finite number.")
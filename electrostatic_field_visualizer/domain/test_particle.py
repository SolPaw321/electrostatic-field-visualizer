"""
Domain model for a test particle.

The test particle is the object whose motion may be simulated in an
external electrostatic field.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from math import isfinite
from typing import ClassVar


@dataclass(frozen=True, slots=True)
class TestParticle:
    """
    Test particle used in motion simulation.

    Parameters
    ----------
    q:
        Electric charge expressed in coulombs [C].

    m:
        Mass expressed in kilograms [kg].

    x, y:
        Initial position expressed in meters [m].

    vx, vy:
        Initial velocity expressed in meters per second [m/s].

    label:
        Optional human-readable particle label.
    """
    __test__: ClassVar[bool] = False

    q: float
    m: float
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    label: str = ""

    def __post_init__(self) -> None:
        _validate_finite_number(self.q, "q")
        _validate_finite_number(self.m, "m")
        _validate_finite_number(self.x, "x")
        _validate_finite_number(self.y, "y")
        _validate_finite_number(self.vx, "vx")
        _validate_finite_number(self.vy, "vy")

        if self.m <= 0.0:
            raise ValueError("m must be positive.")

    @property
    def position(self) -> tuple[float, float]:
        return self.x, self.y

    @property
    def velocity(self) -> tuple[float, float]:
        return self.vx, self.vy

    @property
    def state_vector(self) -> tuple[float, float, float, float]:
        """
        Return state vector ``(x, y, vx, vy)``.
        """

        return self.x, self.y, self.vx, self.vy

    def with_position(self, x: float, y: float) -> TestParticle:
        """
        Return a copy with a new position.
        """

        return replace(self, x=x, y=y)

    def with_velocity(self, vx: float, vy: float) -> TestParticle:
        """
        Return a copy with a new velocity.
        """

        return replace(self, vx=vx, vy=vy)

    def with_state(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
    ) -> TestParticle:
        """
        Return a copy with a new position and velocity.
        """

        return replace(self, x=x, y=y, vx=vx, vy=vy)


def _validate_finite_number(value: float, name: str) -> None:
    if not isfinite(value):
        raise ValueError(f"{name} must be a finite number.")
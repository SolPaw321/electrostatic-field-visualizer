"""
Equations of motion for a test particle.

The state vector is:

    state = (x, y, vx, vy)

The equations of motion are:

    dx/dt = vx
    dy/dt = vy
    dvx/dt = q / m * Ex(x, y)
    dvy/dt = q / m * Ey(x, y)

This module only defines derivatives.
Time integration belongs to the numerics layer.
"""

from __future__ import annotations

from math import isfinite
from typing import TypeAlias

from electrostatic_field_visualizer.config.constants import (
    DEFAULT_EPSILON_R,
    DEFAULT_SOFTENING_LENGTH,
)
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.physics.electrostatics import electric_field_at_point
from electrostatic_field_visualizer.physics.force import acceleration_in_field

StateVector: TypeAlias = tuple[float, float, float, float]


def state_derivative(
    state: StateVector,
    particle_charge: float,
    particle_mass: float,
    charge_system: ChargeSystem,
    epsilon_r: float = DEFAULT_EPSILON_R,
    softening_length: float = DEFAULT_SOFTENING_LENGTH,
) -> StateVector:
    """
    Compute derivative of the state vector.

    Parameters
    ----------
    state:
        Current state vector ``(x, y, vx, vy)``.

    particle_charge:
        Test particle charge expressed in coulombs [C].

    particle_mass:
        Test particle mass expressed in kilograms [kg].

    charge_system:
        Source charge system.

    epsilon_r:
        Relative electric permittivity of the medium.

    softening_length:
        Numerical regularization length expressed in meters [m].

    Returns
    -------
    StateVector
        Derivative ``(dx/dt, dy/dt, dvx/dt, dvy/dt)``.
    """

    x, y, vx, vy = _validate_state_vector(state)

    _validate_finite_number(particle_charge, "particle_charge")
    _validate_positive_mass(particle_mass)

    ex, ey = electric_field_at_point(
        x=x,
        y=y,
        charge_system=charge_system,
        epsilon_r=epsilon_r,
        softening_length=softening_length,
    )

    ax, ay = acceleration_in_field(
        q=particle_charge,
        m=particle_mass,
        ex=ex,
        ey=ey,
    )

    return vx, vy, ax, ay


def state_derivative_for_particle(
    particle: TestParticle,
    charge_system: ChargeSystem,
    epsilon_r: float = DEFAULT_EPSILON_R,
    softening_length: float = DEFAULT_SOFTENING_LENGTH,
) -> StateVector:
    """
    Compute derivative of the state vector for a test particle.
    """

    if not isinstance(particle, TestParticle):
        raise TypeError("particle must be an instance of TestParticle.")

    return state_derivative(
        state=particle.state_vector,
        particle_charge=particle.q,
        particle_mass=particle.m,
        charge_system=charge_system,
        epsilon_r=epsilon_r,
        softening_length=softening_length,
    )


def particle_from_state(
    state: StateVector,
    reference_particle: TestParticle,
) -> TestParticle:
    """
    Build a new test particle from a state vector using charge and mass
    from a reference particle.

    This is useful after a numerical integration step.
    """

    if not isinstance(reference_particle, TestParticle):
        raise TypeError("reference_particle must be an instance of TestParticle.")

    x, y, vx, vy = _validate_state_vector(state)

    return reference_particle.with_state(x=x, y=y, vx=vx, vy=vy)


def _validate_state_vector(state: StateVector) -> StateVector:
    if len(state) != 4:
        raise ValueError("state must contain exactly four values: (x, y, vx, vy).")

    x, y, vx, vy = state

    _validate_finite_number(x, "x")
    _validate_finite_number(y, "y")
    _validate_finite_number(vx, "vx")
    _validate_finite_number(vy, "vy")

    return x, y, vx, vy


def _validate_positive_mass(m: float) -> None:
    _validate_finite_number(m, "particle_mass")

    if m <= 0.0:
        raise ValueError("particle_mass must be positive.")


def _validate_finite_number(value: float, name: str) -> None:
    if not isfinite(value):
        raise ValueError(f"{name} must be a finite number.")
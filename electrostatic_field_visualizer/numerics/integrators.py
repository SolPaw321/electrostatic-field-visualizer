"""
Numerical integrators for test particle motion.

This module contains time integration methods for state vectors:

    state = (x, y, vx, vy)

The physical derivative is supplied from the physics layer. Integrators do not
know details of Coulomb's law; they only advance the state in time.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from math import ceil, isfinite
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from electrostatic_field_visualizer.config.constants import (
    DEFAULT_EPSILON_R,
    DEFAULT_SOFTENING_LENGTH,
)
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.physics.equations import (
    StateVector,
    particle_from_state,
    state_derivative,
)

FloatArray = NDArray[np.float64]
DerivativeFunction = Callable[[StateVector], StateVector]


class Integrator(Protocol):
    """
    Protocol for state-vector integrators.
    """

    name: str

    def step(
        self,
        state: StateVector,
        dt: float,
        derivative: DerivativeFunction,
    ) -> StateVector:
        """
        Advance state by one time step.
        """


@dataclass(frozen=True, slots=True)
class EulerIntegrator:
    """
    Explicit Euler integrator.
    """

    name: str = "euler"

    def step(
        self,
        state: StateVector,
        dt: float,
        derivative: DerivativeFunction,
    ) -> StateVector:
        validate_time_step(dt)
        k1 = derivative(state)
        return _add_state(state, _scale_state(k1, dt))


@dataclass(frozen=True, slots=True)
class EulerCromerIntegrator:
    """
    Euler-Cromer integrator.

    This method first updates velocity and then updates position using the new
    velocity. It is usually more stable than explicit Euler for simple motion
    simulations.
    """

    name: str = "euler_cromer"

    def step(
        self,
        state: StateVector,
        dt: float,
        derivative: DerivativeFunction,
    ) -> StateVector:
        validate_time_step(dt)

        x, y, vx, vy = _validate_state(state)
        _, _, ax, ay = derivative(state)

        vx_new = vx + ax * dt
        vy_new = vy + ay * dt

        x_new = x + vx_new * dt
        y_new = y + vy_new * dt

        return x_new, y_new, vx_new, vy_new


@dataclass(frozen=True, slots=True)
class RungeKutta4Integrator:
    """
    Classical fourth-order Runge-Kutta integrator.
    """

    name: str = "rk4"

    def step(
        self,
        state: StateVector,
        dt: float,
        derivative: DerivativeFunction,
    ) -> StateVector:
        validate_time_step(dt)
        _validate_state(state)

        k1 = derivative(state)
        k2 = derivative(_add_state(state, _scale_state(k1, 0.5 * dt)))
        k3 = derivative(_add_state(state, _scale_state(k2, 0.5 * dt)))
        k4 = derivative(_add_state(state, _scale_state(k3, dt)))

        weighted = tuple(
            (k1_i + 2.0 * k2_i + 2.0 * k3_i + k4_i) / 6.0
            for k1_i, k2_i, k3_i, k4_i in zip(k1, k2, k3, k4, strict=True)
        )

        return _add_state(state, _scale_state(weighted, dt))


@dataclass(frozen=True, slots=True)
class IntegrationResult:
    """
    Result of test particle motion integration.
    """

    time: FloatArray
    x: FloatArray
    y: FloatArray
    vx: FloatArray
    vy: FloatArray

    def __post_init__(self) -> None:
        time = np.asarray(self.time, dtype=np.float64)
        x = np.asarray(self.x, dtype=np.float64)
        y = np.asarray(self.y, dtype=np.float64)
        vx = np.asarray(self.vx, dtype=np.float64)
        vy = np.asarray(self.vy, dtype=np.float64)

        shapes = {time.shape, x.shape, y.shape, vx.shape, vy.shape}
        if len(shapes) != 1:
            raise ValueError(f"All result arrays must have the same shape. Got {shapes}.")

        if time.ndim != 1:
            raise ValueError("Integration result arrays must be one-dimensional.")

        object.__setattr__(self, "time", time)
        object.__setattr__(self, "x", x)
        object.__setattr__(self, "y", y)
        object.__setattr__(self, "vx", vx)
        object.__setattr__(self, "vy", vy)

    @property
    def steps(self) -> int:
        return int(self.time.size)

    @property
    def final_state(self) -> StateVector:
        if self.steps == 0:
            raise ValueError("Integration result is empty.")

        return (
            float(self.x[-1]),
            float(self.y[-1]),
            float(self.vx[-1]),
            float(self.vy[-1]),
        )

    def as_state_array(self) -> FloatArray:
        """
        Return states as array with shape ``(n, 4)``.
        """

        return np.column_stack((self.x, self.y, self.vx, self.vy))


def get_integrator(name: str) -> Integrator:
    """
    Create integrator by name.
    """

    normalized_name = name.strip().lower().replace("-", "_")

    match normalized_name:
        case "euler":
            return EulerIntegrator()
        case "euler_cromer" | "cromer":
            return EulerCromerIntegrator()
        case "rk4" | "runge_kutta_4" | "runge_kutta":
            return RungeKutta4Integrator()
        case _:
            raise ValueError(f"Unsupported integrator: {name!r}.")


def step_particle(
    particle: TestParticle,
    charge_system: ChargeSystem,
    dt: float,
    integrator: Integrator | str = "euler_cromer",
    epsilon_r: float = DEFAULT_EPSILON_R,
    softening_length: float = DEFAULT_SOFTENING_LENGTH,
) -> TestParticle:
    """
    Advance test particle by one time step.
    """

    if not isinstance(particle, TestParticle):
        raise TypeError("particle must be an instance of TestParticle.")

    if not isinstance(charge_system, ChargeSystem):
        raise TypeError("charge_system must be an instance of ChargeSystem.")

    validate_time_step(dt)
    selected_integrator = get_integrator(integrator) if isinstance(integrator, str) else integrator

    def derivative(current_state: StateVector) -> StateVector:
        return state_derivative(
            state=current_state,
            particle_charge=particle.q,
            particle_mass=particle.m,
            charge_system=charge_system,
            epsilon_r=epsilon_r,
            softening_length=softening_length,
        )

    new_state = selected_integrator.step(
        state=particle.state_vector,
        dt=dt,
        derivative=derivative,
    )

    return particle_from_state(state=new_state, reference_particle=particle)


def integrate_particle_motion(
    particle: TestParticle,
    charge_system: ChargeSystem,
    duration: float,
    time_step: float,
    integrator: Integrator | str = "euler_cromer",
    epsilon_r: float = DEFAULT_EPSILON_R,
    softening_length: float = DEFAULT_SOFTENING_LENGTH,
    stop_on_charge_collision: bool = True,
    collision_distance: float = 1.0e-6,
    stop_on_non_finite: bool = True,
) -> IntegrationResult:
    """
    Integrate test particle motion in the field generated by source charges.
    """

    if not isinstance(particle, TestParticle):
        raise TypeError("particle must be an instance of TestParticle.")

    if not isinstance(charge_system, ChargeSystem):
        raise TypeError("charge_system must be an instance of ChargeSystem.")

    validate_duration(duration)
    validate_time_step(time_step)

    if collision_distance <= 0.0:
        raise ValueError("collision_distance must be positive.")

    selected_integrator = get_integrator(integrator) if isinstance(integrator, str) else integrator

    max_steps = ceil(duration / time_step)
    current_particle = particle
    current_time = 0.0

    time_values: list[float] = [current_time]
    x_values: list[float] = [particle.x]
    y_values: list[float] = [particle.y]
    vx_values: list[float] = [particle.vx]
    vy_values: list[float] = [particle.vy]

    for _ in range(max_steps):
        dt = min(time_step, duration - current_time)

        if dt <= 0.0:
            break

        current_particle = step_particle(
            particle=current_particle,
            charge_system=charge_system,
            dt=dt,
            integrator=selected_integrator,
            epsilon_r=epsilon_r,
            softening_length=softening_length,
        )
        current_time += dt

        current_state = current_particle.state_vector

        if stop_on_non_finite and not all(isfinite(value) for value in current_state):
            break

        time_values.append(current_time)
        x_values.append(current_particle.x)
        y_values.append(current_particle.y)
        vx_values.append(current_particle.vx)
        vy_values.append(current_particle.vy)

        if stop_on_charge_collision and _is_near_any_charge(
            particle=current_particle,
            charge_system=charge_system,
            distance=collision_distance,
        ):
            break

    return IntegrationResult(
        time=np.array(time_values, dtype=np.float64),
        x=np.array(x_values, dtype=np.float64),
        y=np.array(y_values, dtype=np.float64),
        vx=np.array(vx_values, dtype=np.float64),
        vy=np.array(vy_values, dtype=np.float64),
    )


def validate_duration(duration: float) -> None:
    if not isfinite(duration):
        raise ValueError("duration must be a finite number.")

    if duration <= 0.0:
        raise ValueError("duration must be positive.")


def validate_time_step(time_step: float) -> None:
    if not isfinite(time_step):
        raise ValueError("time_step must be a finite number.")

    if time_step <= 0.0:
        raise ValueError("time_step must be positive.")


def _validate_state(state: StateVector) -> StateVector:
    if len(state) != 4:
        raise ValueError("state must contain exactly four values: (x, y, vx, vy).")

    if not all(isfinite(value) for value in state):
        raise ValueError("state values must be finite numbers.")

    return state


def _add_state(left: StateVector, right: StateVector) -> StateVector:
    _validate_state(left)
    _validate_state(right)
    return tuple(left_i + right_i for left_i, right_i in zip(left, right, strict=True))


def _scale_state(state: StateVector, factor: float) -> StateVector:
    _validate_state(state)

    if not isfinite(factor):
        raise ValueError("factor must be a finite number.")

    return tuple(value * factor for value in state)


def _is_near_any_charge(
    particle: TestParticle,
    charge_system: ChargeSystem,
    distance: float,
) -> bool:
    distance_squared = distance * distance

    for charge in charge_system:
        dx = particle.x - charge.x
        dy = particle.y - charge.y

        if dx * dx + dy * dy <= distance_squared:
            return True

    return False
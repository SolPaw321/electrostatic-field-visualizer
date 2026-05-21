"""
Tests for numerical integrators.
"""

from __future__ import annotations

import pytest

from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.numerics.integrators import (
    EulerCromerIntegrator,
    EulerIntegrator,
    IntegrationResult,
    RungeKutta4Integrator,
    get_integrator,
    integrate_particle_motion,
    step_particle,
)
from electrostatic_field_visualizer.physics.equations import StateVector


def zero_acceleration_derivative(state: StateVector) -> StateVector:
    x, y, vx, vy = state
    return vx, vy, 0.0, 0.0


def test_get_integrator() -> None:
    assert isinstance(get_integrator("euler"), EulerIntegrator)
    assert isinstance(get_integrator("euler_cromer"), EulerCromerIntegrator)
    assert isinstance(get_integrator("rk4"), RungeKutta4Integrator)


def test_get_integrator_rejects_unknown_name() -> None:
    with pytest.raises(ValueError):
        get_integrator("unknown")


def test_euler_step_constant_velocity() -> None:
    integrator = EulerIntegrator()
    state = (0.0, 0.0, 1.0, -2.0)

    new_state = integrator.step(
        state=state,
        dt=0.1,
        derivative=zero_acceleration_derivative,
    )

    assert new_state == pytest.approx((0.1, -0.2, 1.0, -2.0))


def test_euler_cromer_step_constant_velocity() -> None:
    integrator = EulerCromerIntegrator()
    state = (0.0, 0.0, 1.0, -2.0)

    new_state = integrator.step(
        state=state,
        dt=0.1,
        derivative=zero_acceleration_derivative,
    )

    assert new_state == pytest.approx((0.1, -0.2, 1.0, -2.0))


def test_rk4_step_constant_velocity() -> None:
    integrator = RungeKutta4Integrator()
    state = (0.0, 0.0, 1.0, -2.0)

    new_state = integrator.step(
        state=state,
        dt=0.1,
        derivative=zero_acceleration_derivative,
    )

    assert new_state == pytest.approx((0.1, -0.2, 1.0, -2.0))


def test_step_particle_without_source_charges(test_particle: TestParticle) -> None:
    charge_system = ChargeSystem()

    new_particle = step_particle(
        particle=test_particle,
        charge_system=charge_system,
        dt=0.1,
        integrator="euler_cromer",
    )

    assert new_particle.x == pytest.approx(test_particle.x + test_particle.vx * 0.1)
    assert new_particle.y == pytest.approx(test_particle.y + test_particle.vy * 0.1)
    assert new_particle.vx == pytest.approx(test_particle.vx)
    assert new_particle.vy == pytest.approx(test_particle.vy)


def test_integrate_particle_motion_without_source_charges(
    test_particle: TestParticle,
) -> None:
    charge_system = ChargeSystem()

    result = integrate_particle_motion(
        particle=test_particle,
        charge_system=charge_system,
        duration=0.1,
        time_step=0.01,
        integrator="euler_cromer",
    )

    assert isinstance(result, IntegrationResult)
    assert result.steps == 11
    assert result.x[-1] == pytest.approx(test_particle.x + test_particle.vx * 0.1)
    assert result.y[-1] == pytest.approx(test_particle.y + test_particle.vy * 0.1)
    assert result.vx[-1] == pytest.approx(test_particle.vx)
    assert result.vy[-1] == pytest.approx(test_particle.vy)


def test_integrator_rejects_invalid_time_step() -> None:
    integrator = EulerIntegrator()

    with pytest.raises(ValueError):
        integrator.step(
            state=(0.0, 0.0, 1.0, 1.0),
            dt=0.0,
            derivative=zero_acceleration_derivative,
        )
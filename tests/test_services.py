"""
Tests for service layer.
"""

from __future__ import annotations

import pytest

from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.field import ElectricField
from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.numerics.grid import Grid2D
from electrostatic_field_visualizer.services import (
    FieldComputationMode,
    FieldService,
    PotentialService,
    SimulationRun,
    SimulationService,
)


def test_potential_service_compute(
    single_charge_system: ChargeSystem,
    simple_grid: Grid2D,
) -> None:
    service = PotentialService()

    potential = service.compute(
        charge_system=single_charge_system,
        grid=simple_grid,
    )

    assert isinstance(potential, Potential)
    assert potential.shape == simple_grid.shape


def test_potential_service_value_at_point(
    single_charge_system: ChargeSystem,
) -> None:
    service = PotentialService()

    value = service.value_at_point(
        x=1.0,
        y=0.0,
        charge_system=single_charge_system,
    )

    assert isinstance(value, float)


def test_field_service_compute_direct(
    single_charge_system: ChargeSystem,
    simple_grid: Grid2D,
) -> None:
    service = FieldService()

    field = service.compute(
        charge_system=single_charge_system,
        grid=simple_grid,
        mode=FieldComputationMode.DIRECT,
    )

    assert isinstance(field, ElectricField)
    assert field.shape == simple_grid.shape


def test_field_service_value_at_point(
    single_charge_system: ChargeSystem,
) -> None:
    service = FieldService()

    ex, ey = service.value_at_point(
        x=1.0,
        y=0.0,
        charge_system=single_charge_system,
    )

    assert isinstance(ex, float)
    assert isinstance(ey, float)


def test_simulation_service_create_default_test_particle() -> None:
    service = SimulationService()

    particle = service.create_default_test_particle()

    assert isinstance(particle, TestParticle)


def test_simulation_service_run_without_source_charges(
    test_particle: TestParticle,
) -> None:
    service = SimulationService()
    charge_system = ChargeSystem()

    run = service.run(
        particle=test_particle,
        charge_system=charge_system,
        duration=0.02,
        time_step=0.01,
    )

    assert isinstance(run, SimulationRun)
    assert run.steps == 3
    assert run.final_particle.x == pytest.approx(test_particle.x + 0.02 * test_particle.vx)
    assert run.final_particle.y == pytest.approx(test_particle.y + 0.02 * test_particle.vy)
"""
Tests for serialization and project I/O.
"""

from __future__ import annotations

import json

from electrostatic_field_visualizer.domain.charge import Charge
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.io.project_loader import ProjectLoader, load_project
from electrostatic_field_visualizer.io.project_saver import ProjectSaver, save_project
from electrostatic_field_visualizer.io.serializers import (
    charge_from_dict,
    charge_to_dict,
    project_from_dict,
    project_to_dict,
    simulation_state_from_dict,
    simulation_state_to_dict,
)


def test_charge_serialization_roundtrip() -> None:
    charge = Charge(
        q=1.0e-9,
        x=2.0,
        y=-3.0,
        label="Q1",
    )

    data = charge_to_dict(charge)
    restored = charge_from_dict(data)

    assert restored == charge


def test_simulation_state_serialization_roundtrip() -> None:
    state = SimulationState(
        charge_system=ChargeSystem(
            charges=[
                Charge(q=1.0e-9, x=0.0, y=0.0, label="Q1"),
                Charge(q=-1.0e-9, x=1.0, y=0.0, label="Q2"),
            ],
            max_charges=6,
        ),
        test_particle=TestParticle(
            q=1.0e-9,
            m=1.0e-3,
            x=0.5,
            y=0.0,
            vx=0.0,
            vy=1.0,
        ),
        time=0.25,
    )

    data = simulation_state_to_dict(state)
    restored = simulation_state_from_dict(data)

    assert restored.time == state.time
    assert restored.charge_system.charges == state.charge_system.charges
    assert restored.test_particle == state.test_particle


def test_project_serialization_roundtrip() -> None:
    state = SimulationState(
        charge_system=ChargeSystem(
            charges=[Charge(q=1.0e-9, x=0.0, y=0.0)],
            max_charges=6,
        )
    )

    data = project_to_dict(state)
    restored = project_from_dict(data)

    assert restored.charge_system.charges == state.charge_system.charges


def test_project_saver_and_loader(tmp_path) -> None:
    state = SimulationState(
        charge_system=ChargeSystem(
            charges=[Charge(q=1.0e-9, x=0.0, y=0.0)],
            max_charges=6,
        )
    )

    path = tmp_path / "project.json"

    saved_path = save_project(state, path)
    loaded_state = load_project(saved_path)

    assert loaded_state.charge_system.charges == state.charge_system.charges


def test_project_saver_dumps_and_loader_loads() -> None:
    state = SimulationState(
        charge_system=ChargeSystem(
            charges=[Charge(q=1.0e-9, x=0.0, y=0.0)],
            max_charges=6,
        )
    )

    saver = ProjectSaver()
    loader = ProjectLoader()

    text = saver.dumps(state)
    loaded_state = loader.loads(text)

    assert json.loads(text)["metadata"]["schema_version"] == 1
    assert loaded_state.charge_system.charges == state.charge_system.charges
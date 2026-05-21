"""
Tests for GUI controllers without creating Tkinter windows.
"""

from __future__ import annotations

from electrostatic_field_visualizer.domain.charge import Charge
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.gui.controllers.main_controller import MainController
from electrostatic_field_visualizer.gui.widgets.field_options_panel import FieldViewOptions
from electrostatic_field_visualizer.numerics.solvers import StaticFieldSolution


def test_main_controller_initializes() -> None:
    controller = MainController()

    assert controller.state is not None
    assert controller.charge_controller is not None
    assert controller.simulation_controller is not None


def test_main_controller_adds_charge() -> None:
    controller = MainController()
    charge = Charge(q=1.0e-9, x=0.0, y=0.0)

    state = controller.add_charge(charge)

    assert len(state.charge_system) == 1
    assert state.charge_system[0] == charge


def test_main_controller_sets_test_particle() -> None:
    controller = MainController()
    particle = TestParticle(
        q=1.0e-9,
        m=1.0e-3,
        x=0.0,
        y=0.0,
    )

    state = controller.set_test_particle(particle)

    assert state.test_particle == particle


def test_main_controller_computes_solution() -> None:
    controller = MainController()
    controller.add_charge(Charge(q=1.0e-9, x=0.0, y=0.0))

    options = FieldViewOptions(
        show_potential=True,
        show_equipotential_lines=True,
        show_vectors=True,
        normalize_vectors=True,
        vector_density=8,
        contour_levels=10,
        show_charges=True,
        show_grid=True,
    )

    solution = controller.compute_solution(options)

    assert isinstance(solution, StaticFieldSolution)
    assert solution.potential is not None
    assert solution.electric_field is not None
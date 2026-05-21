"""
Main GUI controller.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

from electrostatic_field_visualizer.config.settings import (
    AppSettings,
    AxisLimits,
    DEFAULT_APP_SETTINGS,
)
from electrostatic_field_visualizer.domain.charge import Charge
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.gui.controllers.charge_controller import (
    ChargeController,
)
from electrostatic_field_visualizer.gui.controllers.simulation_controller import (
    SimulationController,
)
from electrostatic_field_visualizer.gui.widgets.field_options_panel import (
    FieldViewOptions,
)
from electrostatic_field_visualizer.numerics.integrators import IntegrationResult
from electrostatic_field_visualizer.numerics.solvers import (
    StaticFieldSolution,
    solve_static_field,
)


@dataclass()
class MainController:
    """
    Main application controller for GUI.
    """

    settings: AppSettings = DEFAULT_APP_SETTINGS
    on_state_changed: Callable[[SimulationState], None] | None = None

    def __post_init__(self) -> None:
        charge_system = ChargeSystem(
            max_charges=self.settings.charges.max_charges,
        )

        self.state = SimulationState(
            charge_system=charge_system,
            settings=self.settings,
        )

        self.charge_controller = ChargeController(self.state)
        self.simulation_controller = SimulationController(self.state)

    def add_charge(self, charge: Charge) -> SimulationState:
        state = self.charge_controller.add_charge(charge)
        return self._set_state(state)

    def remove_charge(self, index: int) -> SimulationState:
        state = self.charge_controller.remove_charge(index)
        return self._set_state(state)

    def clear_charges(self) -> SimulationState:
        state = self.charge_controller.clear_charges()
        return self._set_state(state)

    def set_test_particle(
        self,
        particle: TestParticle | None,
    ) -> SimulationState:
        state = self.simulation_controller.set_test_particle(particle)
        return self._set_state(state)

    def compute_solution(
        self,
        options: FieldViewOptions,
    ) -> StaticFieldSolution:
        """
        Compute current static field solution.
        """

        settings = self._settings_from_options(options)

        self.state = self.state.with_settings(settings)
        self._sync_child_controllers()

        return solve_static_field(
            charge_system=self.state.charge_system,
            settings=settings,
            compute_potential=(
                options.show_potential
                or options.show_equipotential_lines
            ),
            compute_field=options.show_vectors,
            field_from_potential=False,
        )

    def run_simulation(
        self,
        duration: float,
        time_step: float,
    ) -> IntegrationResult:
        """
        Run test particle simulation.
        """

        return self.simulation_controller.run(
            duration=duration,
            time_step=time_step,
        )

    def _settings_from_options(
            self,
            options: FieldViewOptions,
    ) -> AppSettings:
        settings = self.state.settings

        axis_limits = AxisLimits(
            x_min=options.x_min,
            x_max=options.x_max,
            y_min=options.y_min,
            y_max=options.y_max,
        )

        plot_settings = replace(
            settings.plot,
            axis_limits=axis_limits,
            title=options.plot_title,
            length_unit=options.length_unit,
            show_grid=options.show_grid,
            grid_alpha=options.grid_alpha,
            show_charges=options.show_charges,
        )

        potential_plot_settings = replace(
            settings.potential_plot,
            show_potential=options.show_potential,
            show_equipotential_lines=options.show_equipotential_lines,
            contour_levels=options.contour_levels,
        )

        vector_field_settings = replace(
            settings.vector_field,
            show_vectors=options.show_vectors,
            normalize_vectors=options.normalize_vectors,
            vector_density=options.vector_density,
            min_distance_from_charges=options.min_distance_from_charges,
        )

        return replace(
            settings,
            plot=plot_settings,
            potential_plot=potential_plot_settings,
            vector_field=vector_field_settings,
        )

    def _set_state(self, state: SimulationState) -> SimulationState:
        self.state = state
        self._sync_child_controllers()

        if self.on_state_changed is not None:
            self.on_state_changed(self.state)

        return self.state

    def _sync_child_controllers(self) -> None:
        self.charge_controller.state = self.state
        self.simulation_controller.state = self.state
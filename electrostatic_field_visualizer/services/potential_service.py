"""
Potential service.

This module provides high-level operations related to electric potential.
It is intended to be used by controllers, GUI and scripts.

The service does not know anything about Tkinter or Matplotlib.
"""

from __future__ import annotations

from dataclasses import dataclass

from electrostatic_field_visualizer.config.settings import AppSettings, DEFAULT_APP_SETTINGS
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.numerics.grid import Grid2D, create_grid_from_settings
from electrostatic_field_visualizer.numerics.solvers import compute_potential_solution
from electrostatic_field_visualizer.physics.electrostatics import potential_at_point


@dataclass(frozen=True, slots=True)
class PotentialService:
    """
    High-level service for electric potential computations.
    """

    settings: AppSettings = DEFAULT_APP_SETTINGS

    def __post_init__(self) -> None:
        if not isinstance(self.settings, AppSettings):
            raise TypeError("settings must be an instance of AppSettings.")

    def create_default_grid(self) -> Grid2D:
        """
        Create a numerical grid using service settings.
        """

        return create_grid_from_settings(
            axis_limits=self.settings.plot.axis_limits,
            grid_settings=self.settings.grid,
        )

    def compute(
        self,
        charge_system: ChargeSystem,
        grid: Grid2D | None = None,
        clip: bool = True,
    ) -> Potential:
        """
        Compute electric potential for a charge system.

        Parameters
        ----------
        charge_system:
            Source charge system.

        grid:
            Optional numerical grid. If not provided, the default grid is created
            from service settings.

        clip:
            If True, potential values are clipped using settings.
        """

        _validate_charge_system(charge_system)

        selected_grid = grid if grid is not None else self.create_default_grid()
        _validate_grid(selected_grid)

        max_abs_potential = (
            self.settings.potential_plot.max_abs_potential
            if clip
            else None
        )

        return compute_potential_solution(
            charge_system=charge_system,
            grid=selected_grid,
            epsilon_r=self.settings.medium.epsilon_r,
            softening_length=self.settings.simulation.softening_length,
            max_abs_potential=max_abs_potential,
        )

    def compute_from_state(
        self,
        state: SimulationState,
        grid: Grid2D | None = None,
        clip: bool = True,
    ) -> Potential:
        """
        Compute electric potential from a simulation state.
        """

        if not isinstance(state, SimulationState):
            raise TypeError("state must be an instance of SimulationState.")

        service = self.with_settings(state.settings)

        return service.compute(
            charge_system=state.charge_system,
            grid=grid,
            clip=clip,
        )

    def value_at_point(
        self,
        x: float,
        y: float,
        charge_system: ChargeSystem,
    ) -> float:
        """
        Compute electric potential at a single point.
        """

        _validate_charge_system(charge_system)

        return potential_at_point(
            x=x,
            y=y,
            charge_system=charge_system,
            epsilon_r=self.settings.medium.epsilon_r,
            softening_length=self.settings.simulation.softening_length,
        )

    def with_settings(self, settings: AppSettings) -> PotentialService:
        """
        Return a new service with different settings.
        """

        return PotentialService(settings=settings)


def _validate_charge_system(charge_system: ChargeSystem) -> None:
    if not isinstance(charge_system, ChargeSystem):
        raise TypeError("charge_system must be an instance of ChargeSystem.")


def _validate_grid(grid: Grid2D) -> None:
    if not isinstance(grid, Grid2D):
        raise TypeError("grid must be an instance of Grid2D.")
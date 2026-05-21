"""
Electric field service.

This module provides high-level operations related to electric field
computations. It connects application settings with numerical solvers.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from electrostatic_field_visualizer.config.settings import (
    AppSettings,
    DEFAULT_APP_SETTINGS,
)
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.field import ElectricField
from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.numerics.grid import Grid2D, create_grid_from_settings
from electrostatic_field_visualizer.numerics.solvers import (
    compute_electric_field_from_potential_solution,
    compute_electric_field_solution,
)
from electrostatic_field_visualizer.physics.electrostatics import electric_field_at_point


class FieldComputationMode(StrEnum):
    """
    Available electric field computation modes.
    """

    DIRECT = "direct"
    FROM_POTENTIAL = "from_potential"


@dataclass(frozen=True, slots=True)
class FieldService:
    """
    High-level service for electric field computations.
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

    def compute_direct(
        self,
        charge_system: ChargeSystem,
        grid: Grid2D | None = None,
        clip: bool = True,
        normalize: bool | None = None,
    ) -> ElectricField:
        """
        Compute electric field directly from source charges.
        """

        _validate_charge_system(charge_system)

        selected_grid = grid if grid is not None else self.create_default_grid()
        _validate_grid(selected_grid)

        selected_normalize = (
            self.settings.vector_field.normalize_vectors
            if normalize is None
            else normalize
        )

        max_abs_field = self.settings.vector_field.max_abs_field if clip else None

        return compute_electric_field_solution(
            charge_system=charge_system,
            grid=selected_grid,
            epsilon_r=self.settings.medium.epsilon_r,
            softening_length=self.settings.simulation.softening_length,
            max_abs_field=max_abs_field,
            normalize=selected_normalize,
        )

    def compute_from_potential(
        self,
        potential: Potential,
        clip: bool = True,
        normalize: bool | None = None,
    ) -> ElectricField:
        """
        Compute electric field from electric potential.

        Formula
        -------
        E = -grad(V)
        """

        if not isinstance(potential, Potential):
            raise TypeError("potential must be an instance of Potential.")

        selected_normalize = (
            self.settings.vector_field.normalize_vectors
            if normalize is None
            else normalize
        )

        max_abs_field = self.settings.vector_field.max_abs_field if clip else None

        return compute_electric_field_from_potential_solution(
            potential=potential,
            max_abs_field=max_abs_field,
            normalize=selected_normalize,
        )

    def compute(
        self,
        charge_system: ChargeSystem,
        grid: Grid2D | None = None,
        potential: Potential | None = None,
        mode: FieldComputationMode | str = FieldComputationMode.DIRECT,
        clip: bool = True,
        normalize: bool | None = None,
    ) -> ElectricField:
        """
        Compute electric field using selected computation mode.
        """

        selected_mode = FieldComputationMode(mode)

        match selected_mode:
            case FieldComputationMode.DIRECT:
                return self.compute_direct(
                    charge_system=charge_system,
                    grid=grid,
                    clip=clip,
                    normalize=normalize,
                )

            case FieldComputationMode.FROM_POTENTIAL:
                if potential is None:
                    raise ValueError("potential is required when mode='from_potential'.")

                return self.compute_from_potential(
                    potential=potential,
                    clip=clip,
                    normalize=normalize,
                )

        raise ValueError(f"Unsupported field computation mode: {selected_mode!r}")

    def compute_from_state(
        self,
        state: SimulationState,
        grid: Grid2D | None = None,
        mode: FieldComputationMode | str = FieldComputationMode.DIRECT,
        potential: Potential | None = None,
        clip: bool = True,
        normalize: bool | None = None,
    ) -> ElectricField:
        """
        Compute electric field from a simulation state.
        """

        if not isinstance(state, SimulationState):
            raise TypeError("state must be an instance of SimulationState.")

        service = self.with_settings(state.settings)

        return service.compute(
            charge_system=state.charge_system,
            grid=grid,
            potential=potential,
            mode=mode,
            clip=clip,
            normalize=normalize,
        )

    def value_at_point(
        self,
        x: float,
        y: float,
        charge_system: ChargeSystem,
    ) -> tuple[float, float]:
        """
        Compute electric field at a single point.
        """

        _validate_charge_system(charge_system)

        return electric_field_at_point(
            x=x,
            y=y,
            charge_system=charge_system,
            epsilon_r=self.settings.medium.epsilon_r,
            softening_length=self.settings.simulation.softening_length,
        )

    def with_settings(self, settings: AppSettings) -> FieldService:
        """
        Return a new service with different settings.
        """

        return FieldService(settings=settings)


def _validate_charge_system(charge_system: ChargeSystem) -> None:
    if not isinstance(charge_system, ChargeSystem):
        raise TypeError("charge_system must be an instance of ChargeSystem.")


def _validate_grid(grid: Grid2D) -> None:
    if not isinstance(grid, Grid2D):
        raise TypeError("grid must be an instance of Grid2D.")
"""
High-level numerical solvers.

This module connects domain objects, physics formulas and numerical utilities.
It still remains independent from GUI and plotting.
"""

from __future__ import annotations

from dataclasses import dataclass

from electrostatic_field_visualizer.config.constants import (
    DEFAULT_EPSILON_R,
    DEFAULT_SOFTENING_LENGTH,
)
from electrostatic_field_visualizer.config.settings import AppSettings, DEFAULT_APP_SETTINGS
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.field import ElectricField
from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.numerics.differentiation import electric_field_from_potential
from electrostatic_field_visualizer.numerics.grid import Grid2D, create_grid_from_settings
from electrostatic_field_visualizer.physics.electrostatics import (
    electric_field_on_grid,
    potential_on_grid,
)


@dataclass(frozen=True, slots=True)
class StaticFieldSolution:
    """
    Numerical solution for a static electrostatic configuration.
    """

    grid: Grid2D
    potential: Potential | None = None
    electric_field: ElectricField | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.grid, Grid2D):
            raise TypeError("grid must be an instance of Grid2D.")

        if self.potential is not None and not isinstance(self.potential, Potential):
            raise TypeError("potential must be an instance of Potential or None.")

        if self.electric_field is not None and not isinstance(self.electric_field, ElectricField):
            raise TypeError("electric_field must be an instance of ElectricField or None.")

    def has_potential(self) -> bool:
        return self.potential is not None

    def has_electric_field(self) -> bool:
        return self.electric_field is not None


def compute_potential_solution(
    charge_system: ChargeSystem,
    grid: Grid2D,
    epsilon_r: float = DEFAULT_EPSILON_R,
    softening_length: float = DEFAULT_SOFTENING_LENGTH,
    max_abs_potential: float | None = None,
) -> Potential:
    """
    Compute electric potential on an existing grid.
    """

    _validate_charge_system(charge_system)
    _validate_grid(grid)

    potential = potential_on_grid(
        x=grid.x,
        y=grid.y,
        charge_system=charge_system,
        epsilon_r=epsilon_r,
        softening_length=softening_length,
    )

    if max_abs_potential is not None:
        potential = potential.clipped(max_abs_value=max_abs_potential)

    return potential


def compute_electric_field_solution(
    charge_system: ChargeSystem,
    grid: Grid2D,
    epsilon_r: float = DEFAULT_EPSILON_R,
    softening_length: float = DEFAULT_SOFTENING_LENGTH,
    max_abs_field: float | None = None,
    normalize: bool = False,
) -> ElectricField:
    """
    Compute electric field directly from source charges on an existing grid.
    """

    _validate_charge_system(charge_system)
    _validate_grid(grid)

    field = electric_field_on_grid(
        x=grid.x,
        y=grid.y,
        charge_system=charge_system,
        epsilon_r=epsilon_r,
        softening_length=softening_length,
    )

    if max_abs_field is not None:
        field = field.clipped(max_magnitude=max_abs_field)

    if normalize:
        field = field.normalized()

    return field


def compute_electric_field_from_potential_solution(
    potential: Potential,
    max_abs_field: float | None = None,
    normalize: bool = False,
) -> ElectricField:
    """
    Compute electric field numerically from potential.
    """

    if not isinstance(potential, Potential):
        raise TypeError("potential must be an instance of Potential.")

    field = electric_field_from_potential(potential)

    if max_abs_field is not None:
        field = field.clipped(max_magnitude=max_abs_field)

    if normalize:
        field = field.normalized()

    return field


def solve_static_field(
    charge_system: ChargeSystem,
    settings: AppSettings = DEFAULT_APP_SETTINGS,
    compute_potential: bool = True,
    compute_field: bool = True,
    field_from_potential: bool = False,
) -> StaticFieldSolution:
    """
    Compute potential and/or electric field from application settings.
    """

    _validate_charge_system(charge_system)

    if not isinstance(settings, AppSettings):
        raise TypeError("settings must be an instance of AppSettings.")

    grid = create_grid_from_settings(
        axis_limits=settings.plot.axis_limits,
        grid_settings=settings.grid,
    )

    potential: Potential | None = None
    field: ElectricField | None = None

    if compute_potential or field_from_potential:
        potential = compute_potential_solution(
            charge_system=charge_system,
            grid=grid,
            epsilon_r=settings.medium.epsilon_r,
            softening_length=settings.simulation.softening_length,
            max_abs_potential=settings.potential_plot.max_abs_potential,
        )

    if compute_field:
        if field_from_potential:
            if potential is None:
                raise RuntimeError("potential is required to compute field from potential.")

            field = compute_electric_field_from_potential_solution(
                potential=potential,
                max_abs_field=settings.vector_field.max_abs_field,
                normalize=settings.vector_field.normalize_vectors,
            )
        else:
            field = compute_electric_field_solution(
                charge_system=charge_system,
                grid=grid,
                epsilon_r=settings.medium.epsilon_r,
                softening_length=settings.simulation.softening_length,
                max_abs_field=settings.vector_field.max_abs_field,
                normalize=settings.vector_field.normalize_vectors,
            )

    if not compute_potential:
        potential = None

    return StaticFieldSolution(
        grid=grid,
        potential=potential,
        electric_field=field,
    )


def _validate_charge_system(charge_system: ChargeSystem) -> None:
    if not isinstance(charge_system, ChargeSystem):
        raise TypeError("charge_system must be an instance of ChargeSystem.")


def _validate_grid(grid: Grid2D) -> None:
    if not isinstance(grid, Grid2D):
        raise TypeError("grid must be an instance of Grid2D.")
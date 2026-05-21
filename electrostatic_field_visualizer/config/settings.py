"""
Default application settings.

This module stores configuration objects only.
It should not contain GUI logic, plotting logic or physical computations.

All physical values are stored in SI units.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from electrostatic_field_visualizer.config.constants import (
    DEFAULT_EPSILON_R,
    DEFAULT_MAX_FIELD_MAGNITUDE,
    DEFAULT_MAX_POTENTIAL_MAGNITUDE,
    DEFAULT_SOFTENING_LENGTH,
    MIN_EPSILON_R,
)


@dataclass(frozen=True, slots=True)
class AxisLimits:
    """
    Plot axis limits.

    Values are expressed in meters.
    """

    x_min: float = -10.0
    x_max: float = 10.0
    y_min: float = -10.0
    y_max: float = 10.0

    def __post_init__(self) -> None:
        if self.x_min >= self.x_max:
            raise ValueError("x_min must be smaller than x_max.")

        if self.y_min >= self.y_max:
            raise ValueError("y_min must be smaller than y_max.")


@dataclass(frozen=True, slots=True)
class GridSettings:
    """
    Numerical grid settings.

    The grid is used for computing potential and electric field values.
    """

    points_x: int = 250
    points_y: int = 250

    def __post_init__(self) -> None:
        if self.points_x < 2:
            raise ValueError("points_x must be at least 2.")

        if self.points_y < 2:
            raise ValueError("points_y must be at least 2.")


@dataclass(frozen=True, slots=True)
class PlotSettings:
    """
    General plot settings.
    """

    axis_limits: AxisLimits = field(default_factory=AxisLimits)
    title: str = "Rozkład pola elektrostatycznego"
    length_unit: str = "m"
    show_grid: bool = True
    grid_alpha: float = 0.25
    equal_aspect: bool = True
    show_charges: bool = True
    show_test_particle_preview: bool = False

    def __post_init__(self) -> None:
        if not 0.0 <= self.grid_alpha <= 1.0:
            raise ValueError("grid_alpha must be between 0 and 1.")


@dataclass(frozen=True, slots=True)
class PotentialPlotSettings:
    """
    Settings for potential and equipotential lines.

    Potential is expressed in volts.
    """

    show_potential: bool = False
    show_equipotential_lines: bool = False
    contour_levels: int = 25
    max_abs_potential: float = DEFAULT_MAX_POTENTIAL_MAGNITUDE

    def __post_init__(self) -> None:
        if self.contour_levels < 1:
            raise ValueError("contour_levels must be positive.")

        if self.max_abs_potential <= 0.0:
            raise ValueError("max_abs_potential must be positive.")


@dataclass(frozen=True, slots=True)
class VectorFieldSettings:
    """
    Settings for electric field vectors.

    Electric field is expressed in newtons per coulomb:

        N / C

    equivalently:

        V / m
    """

    show_vectors: bool = False
    vector_density: int = 20
    vector_scale: float = 1.0
    normalize_vectors: bool = True
    max_abs_field: float = DEFAULT_MAX_FIELD_MAGNITUDE
    min_distance_from_charges: float = 0.25

    def __post_init__(self) -> None:
        if self.vector_density < 1:
            raise ValueError("vector_density must be at least 1.")

        if self.vector_scale <= 0.0:
            raise ValueError("vector_scale must be positive.")

        if self.max_abs_field <= 0.0:
            raise ValueError("max_abs_field must be positive.")


@dataclass(frozen=True, slots=True)
class ChargeSettings:
    """
    Default settings for source charges.

    Charge values are expressed in coulombs.
    Position values are expressed in meters.
    """

    max_charges: int = 6
    default_charge: float = 1.0e-9
    default_x: float = 0.0
    default_y: float = 0.0
    positive_charge_color: str = "red"
    negative_charge_color: str = "blue"
    neutral_charge_color: str = "gold"

    def __post_init__(self) -> None:
        if self.max_charges < 1:
            raise ValueError("max_charges must be at least 1.")


@dataclass(frozen=True, slots=True)
class TestParticleSettings:
    """
    Default settings for the test particle.

    Charge is expressed in coulombs.
    Mass is expressed in kilograms.
    Position is expressed in meters.
    Velocity is expressed in meters per second.
    """

    charge: float = 1.0e-9
    mass: float = 1.0e-3

    x: float = 0.0
    y: float = 0.0

    vx: float = 0.0
    vy: float = 0.0

    def __post_init__(self) -> None:
        if self.mass <= 0.0:
            raise ValueError("Test particle mass must be positive.")


@dataclass(frozen=True, slots=True)
class SimulationSettings:
    """
    Settings for numerical simulation of test particle motion.
    """

    duration: float = 6.0
    time_step: float = 0.005
    integrator_name: str = "euler_cromer"

    softening_length: float = DEFAULT_SOFTENING_LENGTH
    stop_on_charge_collision: bool = True
    collision_distance: float = 1.0e-6

    def __post_init__(self) -> None:
        if self.duration <= 0.0:
            raise ValueError("duration must be positive.")

        if self.time_step <= 0.0:
            raise ValueError("time_step must be positive.")

        if self.softening_length < 0.0:
            raise ValueError("softening_length cannot be negative.")

        if self.collision_distance <= 0.0:
            raise ValueError("collision_distance must be positive.")


@dataclass(frozen=True, slots=True)
class MediumSettings:
    """
    Settings of the electrostatic medium.
    """

    epsilon_r: float = DEFAULT_EPSILON_R

    def __post_init__(self) -> None:
        if self.epsilon_r < MIN_EPSILON_R:
            raise ValueError(f"epsilon_r must be greater than or equal to {MIN_EPSILON_R}.")


@dataclass(frozen=True, slots=True)
class AppSettings:
    """
    Global application settings.

    This object groups all smaller configuration objects.
    """

    medium: MediumSettings = field(default_factory=MediumSettings)
    grid: GridSettings = field(default_factory=GridSettings)
    plot: PlotSettings = field(default_factory=PlotSettings)
    potential_plot: PotentialPlotSettings = field(default_factory=PotentialPlotSettings)
    vector_field: VectorFieldSettings = field(default_factory=VectorFieldSettings)
    charges: ChargeSettings = field(default_factory=ChargeSettings)
    test_particle: TestParticleSettings = field(default_factory=TestParticleSettings)
    simulation: SimulationSettings = field(default_factory=SimulationSettings)


DEFAULT_APP_SETTINGS = AppSettings()
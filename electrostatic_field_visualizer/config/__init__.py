"""
Configuration package for the Electrostatic Field Visualizer.

This package contains:
- physical constants,
- default application settings,
- unit conversion utilities.

All physical values used internally by the application should be stored
in SI units.
"""

from electrostatic_field_visualizer.config.constants import (
    COULOMB_CONSTANT,
    DEFAULT_EPSILON_R,
    DEFAULT_MAX_FIELD_MAGNITUDE,
    DEFAULT_MAX_POTENTIAL_MAGNITUDE,
    DEFAULT_SOFTENING_LENGTH,
    EPSILON_0,
    MIN_EPSILON_R,
)

from electrostatic_field_visualizer.config.settings import (
    AppSettings,
    AxisLimits,
    ChargeSettings,
    GridSettings,
    MediumSettings,
    PlotSettings,
    PotentialPlotSettings,
    SimulationSettings,
    TestParticleSettings,
    VectorFieldSettings,
    DEFAULT_APP_SETTINGS,
)

from electrostatic_field_visualizer.config.units import (
    Quantity,
    UnitDefinition,
    UnitRegistry,
    DEFAULT_UNIT_REGISTRY,
)

__all__ = [
    "EPSILON_0",
    "COULOMB_CONSTANT",
    "DEFAULT_EPSILON_R",
    "MIN_EPSILON_R",
    "DEFAULT_SOFTENING_LENGTH",
    "DEFAULT_MAX_FIELD_MAGNITUDE",
    "DEFAULT_MAX_POTENTIAL_MAGNITUDE",
    "AxisLimits",
    "GridSettings",
    "PlotSettings",
    "PotentialPlotSettings",
    "VectorFieldSettings",
    "ChargeSettings",
    "TestParticleSettings",
    "SimulationSettings",
    "MediumSettings",
    "AppSettings",
    "DEFAULT_APP_SETTINGS",
    "Quantity",
    "UnitDefinition",
    "UnitRegistry",
    "DEFAULT_UNIT_REGISTRY",
]
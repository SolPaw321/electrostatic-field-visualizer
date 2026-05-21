"""
Electrostatic Field Visualizer.

A Python package for visualizing electrostatic potential, electric field
vectors and test particle motion for systems of point charges.

The package is organized into layers:

- config: application constants, settings and units,
- domain: core domain models,
- physics: physical equations,
- numerics: numerical methods and solvers,
- services: high-level application services,
- io: saving, loading and exporting data,
- visualization: Matplotlib-based plotting,
- gui: Tkinter-based graphical interface.

The top-level package intentionally avoids importing GUI components.
"""

from __future__ import annotations

from electrostatic_field_visualizer.config import (
    AppSettings,
    DEFAULT_APP_SETTINGS,
)
from electrostatic_field_visualizer.domain import (
    Charge,
    ChargeSystem,
    ElectricField,
    Potential,
    SimulationState,
    TestParticle,
)

__version__ = "0.1.0"
__author__ = "Geometry_Player 1"
__project_name__ = "electrostatic-field-visualizer"

__all__ = [
    "__version__",
    "__author__",
    "__project_name__",
    "AppSettings",
    "DEFAULT_APP_SETTINGS",
    "Charge",
    "ChargeSystem",
    "TestParticle",
    "ElectricField",
    "Potential",
    "SimulationState",
]
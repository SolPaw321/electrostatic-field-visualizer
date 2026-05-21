"""
Domain package for the Electrostatic Field Visualizer.

The domain layer defines core project objects:
- source charges,
- charge systems,
- test particles,
- sampled electric fields,
- sampled electric potentials,
- global simulation state.

This package should stay independent from GUI, plotting and numerical solvers.
"""

from electrostatic_field_visualizer.domain.charge import Charge
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.field import ElectricField
from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.domain.test_particle import TestParticle

__all__ = [
    "Charge",
    "ChargeSystem",
    "ElectricField",
    "Potential",
    "SimulationState",
    "TestParticle",
]
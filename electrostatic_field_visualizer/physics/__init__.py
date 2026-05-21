"""
Physics package for the Electrostatic Field Visualizer.

This package contains pure physical equations and computations:
- electrostatic potential,
- electric field,
- electric force,
- energy,
- equations of motion.

This package should stay independent from GUI and plotting.
"""

from electrostatic_field_visualizer.physics.electrostatics import (
    effective_coulomb_constant,
    potential_at_point,
    electric_field_at_point,
    potential_on_grid,
    electric_field_on_grid,
)

from electrostatic_field_visualizer.physics.force import (
    electric_force,
    acceleration_from_force,
    acceleration_in_field,
    force_on_particle,
    acceleration_on_particle,
    force_on_particle_from_charge_system,
    acceleration_on_particle_from_charge_system,
)

from electrostatic_field_visualizer.physics.energy import (
    kinetic_energy,
    kinetic_energy_of_particle,
    electric_potential_energy,
    potential_energy_of_particle,
    interaction_energy_between_charges,
    total_interaction_energy,
    total_mechanical_energy,
)

from electrostatic_field_visualizer.physics.equations import (
    StateVector,
    state_derivative,
    state_derivative_for_particle,
    particle_from_state,
)

__all__ = [
    "effective_coulomb_constant",
    "potential_at_point",
    "electric_field_at_point",
    "potential_on_grid",
    "electric_field_on_grid",
    "electric_force",
    "acceleration_from_force",
    "acceleration_in_field",
    "force_on_particle",
    "acceleration_on_particle",
    "force_on_particle_from_charge_system",
    "acceleration_on_particle_from_charge_system",
    "kinetic_energy",
    "kinetic_energy_of_particle",
    "electric_potential_energy",
    "potential_energy_of_particle",
    "interaction_energy_between_charges",
    "total_interaction_energy",
    "total_mechanical_energy",
    "StateVector",
    "state_derivative",
    "state_derivative_for_particle",
    "particle_from_state",
]
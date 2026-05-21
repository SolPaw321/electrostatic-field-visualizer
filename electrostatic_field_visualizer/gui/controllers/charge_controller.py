"""
Charge controller.
"""

from __future__ import annotations

from dataclasses import dataclass

from electrostatic_field_visualizer.domain.charge import Charge
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.simulation_state import SimulationState


@dataclass(slots=True)
class ChargeController:
    """
    Controller responsible for source charge operations.
    """

    state: SimulationState

    def add_charge(self, charge: Charge) -> SimulationState:
        """
        Return new state with added charge.
        """

        if not isinstance(charge, Charge):
            raise TypeError("charge must be an instance of Charge.")

        charge_system = self.state.charge_system.copy()
        charge_system.add(charge)

        self.state = self.state.with_charge_system(charge_system)
        return self.state

    def remove_charge(self, index: int) -> SimulationState:
        """
        Return new state with removed charge.
        """

        charge_system = self.state.charge_system.copy()
        charge_system.remove_at(index)

        self.state = self.state.with_charge_system(charge_system)
        return self.state

    def clear_charges(self) -> SimulationState:
        """
        Return new state with empty charge system.
        """

        charge_system = ChargeSystem(
            max_charges=self.state.charge_system.max_charges,
        )

        self.state = self.state.with_charge_system(charge_system)
        return self.state
"""
Domain model for the global simulation state.

The state groups the physical objects and configuration selected by the user.
It does not perform calculations or plotting.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from math import isfinite

from electrostatic_field_visualizer.config.settings import (
    AppSettings,
    DEFAULT_APP_SETTINGS,
)
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.test_particle import TestParticle


@dataclass(frozen=True, slots=True)
class SimulationState:
    """
    State of the whole electrostatic simulation.
    """

    charge_system: ChargeSystem = field(default_factory=ChargeSystem)
    test_particle: TestParticle | None = None
    settings: AppSettings = DEFAULT_APP_SETTINGS
    time: float = 0.0

    def __post_init__(self) -> None:
        if not isinstance(self.charge_system, ChargeSystem):
            raise TypeError("charge_system must be an instance of ChargeSystem.")

        if self.test_particle is not None and not isinstance(self.test_particle, TestParticle):
            raise TypeError("test_particle must be an instance of TestParticle or None.")

        if not isinstance(self.settings, AppSettings):
            raise TypeError("settings must be an instance of AppSettings.")

        if not isfinite(self.time):
            raise ValueError("time must be a finite number.")

        if self.time < 0.0:
            raise ValueError("time cannot be negative.")

    def with_charge_system(self, charge_system: ChargeSystem) -> SimulationState:
        """
        Return a copy with a different charge system.
        """

        return replace(self, charge_system=charge_system)

    def with_test_particle(self, test_particle: TestParticle | None) -> SimulationState:
        """
        Return a copy with a different test particle.
        """

        return replace(self, test_particle=test_particle)

    def with_settings(self, settings: AppSettings) -> SimulationState:
        """
        Return a copy with different application settings.
        """

        return replace(self, settings=settings)

    def with_time(self, time: float) -> SimulationState:
        """
        Return a copy with a different simulation time.
        """

        return replace(self, time=time)

    def reset_time(self) -> SimulationState:
        """
        Return a copy with simulation time set to zero.
        """

        return replace(self, time=0.0)

    def has_test_particle(self) -> bool:
        return self.test_particle is not None
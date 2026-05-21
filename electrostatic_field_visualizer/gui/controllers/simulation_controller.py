"""
Simulation controller.
"""

from __future__ import annotations

from dataclasses import dataclass

from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.numerics.integrators import (
    IntegrationResult,
    integrate_particle_motion,
)


@dataclass(slots=True)
class SimulationController:
    """
    Controller responsible for test particle simulation.
    """

    state: SimulationState

    def set_test_particle(
        self,
        particle: TestParticle | None,
    ) -> SimulationState:
        """
        Return state with selected test particle.
        """

        self.state = self.state.with_test_particle(particle)
        return self.state

    def run(
        self,
        duration: float | None = None,
        time_step: float | None = None,
    ) -> IntegrationResult:
        """
        Run complete particle motion simulation.
        """

        if self.state.test_particle is None:
            raise ValueError("Najpierw ustaw ładunek próbny.")

        settings = self.state.settings

        selected_duration = (
            settings.simulation.duration
            if duration is None
            else duration
        )

        selected_time_step = (
            settings.simulation.time_step
            if time_step is None
            else time_step
        )

        return integrate_particle_motion(
            particle=self.state.test_particle,
            charge_system=self.state.charge_system,
            duration=selected_duration,
            time_step=selected_time_step,
            integrator=settings.simulation.integrator_name,
            epsilon_r=settings.medium.epsilon_r,
            softening_length=settings.simulation.softening_length,
            stop_on_charge_collision=settings.simulation.stop_on_charge_collision,
            collision_distance=settings.simulation.collision_distance,
        )
"""
Simulation service.

This module provides high-level operations for test particle motion.
It uses numerical integrators and domain objects, but remains independent
from GUI and plotting.
"""

from __future__ import annotations

from dataclasses import dataclass

from electrostatic_field_visualizer.config.settings import (
    AppSettings,
    DEFAULT_APP_SETTINGS,
)
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.numerics.integrators import (
    IntegrationResult,
    integrate_particle_motion,
    step_particle,
)


@dataclass(frozen=True, slots=True)
class SimulationRun:
    """
    Result of a complete test particle simulation.
    """

    initial_particle: TestParticle
    final_particle: TestParticle
    result: IntegrationResult

    def __post_init__(self) -> None:
        if not isinstance(self.initial_particle, TestParticle):
            raise TypeError("initial_particle must be an instance of TestParticle.")

        if not isinstance(self.final_particle, TestParticle):
            raise TypeError("final_particle must be an instance of TestParticle.")

        if not isinstance(self.result, IntegrationResult):
            raise TypeError("result must be an instance of IntegrationResult.")

    @property
    def duration(self) -> float:
        if self.result.steps == 0:
            return 0.0

        return float(self.result.time[-1])

    @property
    def steps(self) -> int:
        return self.result.steps


@dataclass(frozen=True, slots=True)
class SimulationService:
    """
    High-level service for test particle motion simulation.
    """

    settings: AppSettings = DEFAULT_APP_SETTINGS

    def __post_init__(self) -> None:
        if not isinstance(self.settings, AppSettings):
            raise TypeError("settings must be an instance of AppSettings.")

    def create_default_test_particle(self) -> TestParticle:
        """
        Create a test particle using service settings.
        """

        settings = self.settings.test_particle

        return TestParticle(
            q=settings.charge,
            m=settings.mass,
            x=settings.x,
            y=settings.y,
            vx=settings.vx,
            vy=settings.vy,
            label="test particle",
        )

    def step(
        self,
        particle: TestParticle,
        charge_system: ChargeSystem,
        dt: float | None = None,
    ) -> TestParticle:
        """
        Advance a test particle by one time step.
        """

        _validate_particle(particle)
        _validate_charge_system(charge_system)

        selected_dt = self.settings.simulation.time_step if dt is None else dt

        return step_particle(
            particle=particle,
            charge_system=charge_system,
            dt=selected_dt,
            integrator=self.settings.simulation.integrator_name,
            epsilon_r=self.settings.medium.epsilon_r,
            softening_length=self.settings.simulation.softening_length,
        )

    def step_state(
        self,
        state: SimulationState,
        dt: float | None = None,
    ) -> SimulationState:
        """
        Advance simulation state by one time step.

        The method returns a new SimulationState.
        """

        if not isinstance(state, SimulationState):
            raise TypeError("state must be an instance of SimulationState.")

        if state.test_particle is None:
            raise ValueError("state does not contain a test particle.")

        service = self.with_settings(state.settings)
        selected_dt = state.settings.simulation.time_step if dt is None else dt

        new_particle = service.step(
            particle=state.test_particle,
            charge_system=state.charge_system,
            dt=selected_dt,
        )

        return state.with_test_particle(new_particle).with_time(state.time + selected_dt)

    def run(
        self,
        particle: TestParticle,
        charge_system: ChargeSystem,
        duration: float | None = None,
        time_step: float | None = None,
    ) -> SimulationRun:
        """
        Run complete test particle motion simulation.
        """

        _validate_particle(particle)
        _validate_charge_system(charge_system)

        selected_duration = (
            self.settings.simulation.duration
            if duration is None
            else duration
        )

        selected_time_step = (
            self.settings.simulation.time_step
            if time_step is None
            else time_step
        )

        result = integrate_particle_motion(
            particle=particle,
            charge_system=charge_system,
            duration=selected_duration,
            time_step=selected_time_step,
            integrator=self.settings.simulation.integrator_name,
            epsilon_r=self.settings.medium.epsilon_r,
            softening_length=self.settings.simulation.softening_length,
            stop_on_charge_collision=self.settings.simulation.stop_on_charge_collision,
            collision_distance=self.settings.simulation.collision_distance,
        )

        x, y, vx, vy = result.final_state
        final_particle = particle.with_state(x=x, y=y, vx=vx, vy=vy)

        return SimulationRun(
            initial_particle=particle,
            final_particle=final_particle,
            result=result,
        )

    def run_from_state(
        self,
        state: SimulationState,
        duration: float | None = None,
        time_step: float | None = None,
    ) -> SimulationRun:
        """
        Run test particle simulation using a simulation state.
        """

        if not isinstance(state, SimulationState):
            raise TypeError("state must be an instance of SimulationState.")

        if state.test_particle is None:
            raise ValueError("state does not contain a test particle.")

        service = self.with_settings(state.settings)

        return service.run(
            particle=state.test_particle,
            charge_system=state.charge_system,
            duration=duration,
            time_step=time_step,
        )

    def with_settings(self, settings: AppSettings) -> SimulationService:
        """
        Return a new service with different settings.
        """

        return SimulationService(settings=settings)


def _validate_particle(particle: TestParticle) -> None:
    if not isinstance(particle, TestParticle):
        raise TypeError("particle must be an instance of TestParticle.")


def _validate_charge_system(charge_system: ChargeSystem) -> None:
    if not isinstance(charge_system, ChargeSystem):
        raise TypeError("charge_system must be an instance of ChargeSystem.")
"""
Test particle simulation panel.
"""

from __future__ import annotations

from collections.abc import Callable
import tkinter as tk
from tkinter import ttk

from electrostatic_field_visualizer.config.settings import (
    AppSettings,
    DEFAULT_APP_SETTINGS,
)
from electrostatic_field_visualizer.config.units import (
    DEFAULT_UNIT_REGISTRY,
    Quantity,
    UnitRegistry,
)
from electrostatic_field_visualizer.domain.test_particle import TestParticle


class SimulationPanel(ttk.LabelFrame):
    """
    Panel with test particle initial conditions and simulation parameters.
    """

    def __init__(
        self,
        master: tk.Misc,
        on_set_particle: Callable[[TestParticle], None],
        on_run_simulation: Callable[[float, float], None],
        settings: AppSettings = DEFAULT_APP_SETTINGS,
        unit_registry: UnitRegistry = DEFAULT_UNIT_REGISTRY,
    ) -> None:
        super().__init__(master, text="Ładunek próbny")

        self._on_set_particle = on_set_particle
        self._on_run_simulation = on_run_simulation
        self._settings = settings
        self._unit_registry = unit_registry

        particle = settings.test_particle
        simulation = settings.simulation

        self._q_value = tk.StringVar(value=str(particle.charge))
        self._q_unit = tk.StringVar(value="C")

        self._m_value = tk.StringVar(value=str(particle.mass))
        self._m_unit = tk.StringVar(value="kg")

        self._x_value = tk.StringVar(value=str(particle.x))
        self._y_value = tk.StringVar(value=str(particle.y))
        self._position_unit = tk.StringVar(value="m")

        self._vx_value = tk.StringVar(value=str(particle.vx))
        self._vy_value = tk.StringVar(value=str(particle.vy))
        self._velocity_unit = tk.StringVar(value="m/s")

        self._duration = tk.StringVar(value=str(simulation.duration))
        self._time_step = tk.StringVar(value=str(simulation.time_step))

        self._build()

    def get_particle(self) -> TestParticle:
        """
        Build a test particle from GUI entries.
        """

        q = self._unit_registry.to_si(
            self._read_float(self._q_value.get(), "q"),
            self._q_unit.get(),
        )
        m = self._unit_registry.to_si(
            self._read_float(self._m_value.get(), "m"),
            self._m_unit.get(),
        )
        x = self._unit_registry.to_si(
            self._read_float(self._x_value.get(), "x"),
            self._position_unit.get(),
        )
        y = self._unit_registry.to_si(
            self._read_float(self._y_value.get(), "y"),
            self._position_unit.get(),
        )
        vx = self._unit_registry.to_si(
            self._read_float(self._vx_value.get(), "vx"),
            self._velocity_unit.get(),
        )
        vy = self._unit_registry.to_si(
            self._read_float(self._vy_value.get(), "vy"),
            self._velocity_unit.get(),
        )

        return TestParticle(
            q=q,
            m=m,
            x=x,
            y=y,
            vx=vx,
            vy=vy,
            label="test particle",
        )

    def get_duration_and_time_step(self) -> tuple[float, float]:
        """
        Return simulation duration and time step in seconds.
        """

        duration = self._read_float(self._duration.get(), "czas symulacji")
        time_step = self._read_float(self._time_step.get(), "krok czasowy")

        if duration <= 0.0:
            raise ValueError("Czas symulacji musi być dodatni.")

        if time_step <= 0.0:
            raise ValueError("Krok czasowy musi być dodatni.")

        return duration, time_step

    def _build(self) -> None:
        padding = {"padx": 4, "pady": 3}
        self.columnconfigure(1, weight=1)

        row = 0

        row = self._add_quantity_row(
            row,
            label="q",
            value_var=self._q_value,
            unit_var=self._q_unit,
            units=self._unit_registry.units_for(Quantity.CHARGE),
        )

        row = self._add_quantity_row(
            row,
            label="m",
            value_var=self._m_value,
            unit_var=self._m_unit,
            units=self._unit_registry.units_for(Quantity.MASS),
        )

        ttk.Separator(self).grid(
            row=row,
            column=0,
            columnspan=3,
            sticky="ew",
            **padding,
        )
        row += 1

        row = self._add_quantity_row(
            row,
            label="x",
            value_var=self._x_value,
            unit_var=self._position_unit,
            units=self._unit_registry.units_for(Quantity.LENGTH),
        )

        ttk.Label(self, text="y").grid(row=row, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._y_value, width=10).grid(
            row=row,
            column=1,
            sticky="ew",
            **padding,
        )
        row += 1

        row = self._add_quantity_row(
            row,
            label="vx",
            value_var=self._vx_value,
            unit_var=self._velocity_unit,
            units=self._unit_registry.units_for(Quantity.VELOCITY),
        )

        ttk.Label(self, text="vy").grid(row=row, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._vy_value, width=10).grid(
            row=row,
            column=1,
            sticky="ew",
            **padding,
        )
        row += 1

        ttk.Separator(self).grid(
            row=row,
            column=0,
            columnspan=3,
            sticky="ew",
            **padding,
        )
        row += 1

        ttk.Label(self, text="czas [s]").grid(row=row, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._duration, width=10).grid(
            row=row,
            column=1,
            columnspan=2,
            sticky="ew",
            **padding,
        )
        row += 1

        ttk.Label(self, text="dt [s]").grid(row=row, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._time_step, width=10).grid(
            row=row,
            column=1,
            columnspan=2,
            sticky="ew",
            **padding,
        )
        row += 1

        ttk.Button(
            self,
            text="Ustaw cząstkę",
            command=self._handle_set_particle,
        ).grid(row=row, column=0, columnspan=3, sticky="ew", **padding)
        row += 1

        ttk.Button(
            self,
            text="Symuluj ruch",
            command=self._handle_run_simulation,
        ).grid(row=row, column=0, columnspan=3, sticky="ew", **padding)

    def _add_quantity_row(
        self,
        row: int,
        label: str,
        value_var: tk.StringVar,
        unit_var: tk.StringVar,
        units: tuple[str, ...],
    ) -> int:
        padding = {"padx": 4, "pady": 3}

        ttk.Label(self, text=label).grid(row=row, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=value_var, width=10).grid(
            row=row,
            column=1,
            sticky="ew",
            **padding,
        )
        ttk.Combobox(
            self,
            textvariable=unit_var,
            values=units,
            width=7,
            state="readonly",
        ).grid(row=row, column=2, sticky="ew", **padding)

        return row + 1

    def _handle_set_particle(self) -> None:
        self._on_set_particle(self.get_particle())

    def _handle_run_simulation(self) -> None:
        particle = self.get_particle()
        self._on_set_particle(particle)

        duration, time_step = self.get_duration_and_time_step()
        self._on_run_simulation(duration, time_step)

    @staticmethod
    def _read_float(value: str, name: str) -> float:
        try:
            return float(value)
        except ValueError as error:
            raise ValueError(f"{name} musi być liczbą.") from error
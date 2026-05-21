"""
Plot settings panel.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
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


@dataclass(frozen=True, slots=True)
class PlotViewOptions:
    """
    Plot settings selected in GUI.

    Axis limits are returned in SI units, i.e. meters.
    """

    title: str
    length_unit: str
    x_min: float
    x_max: float
    y_min: float
    y_max: float


class PlotSettingsPanel(ttk.LabelFrame):
    """
    Panel containing general plot settings.
    """

    def __init__(
        self,
        master: tk.Misc,
        settings: AppSettings = DEFAULT_APP_SETTINGS,
        on_change: Callable[[], None] | None = None,
        unit_registry: UnitRegistry = DEFAULT_UNIT_REGISTRY,
    ) -> None:
        super().__init__(master, text="Ustawienia wykresu")

        self._on_change = on_change
        self._unit_registry = unit_registry

        axis_limits = settings.plot.axis_limits

        self._title = tk.StringVar(value=settings.plot.title)
        self._length_unit = tk.StringVar(value=settings.plot.length_unit)
        self._current_length_unit = settings.plot.length_unit

        self._x_min = tk.StringVar(
            value=self._format_number(
                self._unit_registry.from_si(axis_limits.x_min, self._current_length_unit)
            )
        )
        self._x_max = tk.StringVar(
            value=self._format_number(
                self._unit_registry.from_si(axis_limits.x_max, self._current_length_unit)
            )
        )
        self._y_min = tk.StringVar(
            value=self._format_number(
                self._unit_registry.from_si(axis_limits.y_min, self._current_length_unit)
            )
        )
        self._y_max = tk.StringVar(
            value=self._format_number(
                self._unit_registry.from_si(axis_limits.y_max, self._current_length_unit)
            )
        )

        self._unit_label = tk.StringVar(value=f"Granice osi [{self._current_length_unit}]")

        self._build()

    def get_options(self) -> PlotViewOptions:
        """
        Return current plot settings.
        """

        unit = self._length_unit.get()

        if self._unit_registry.quantity_of(unit) != Quantity.LENGTH:
            raise ValueError("Wybrana jednostka nie jest jednostką długości.")

        x_min = self._unit_registry.to_si(
            self._read_float(self._x_min.get(), "x min"),
            unit,
        )
        x_max = self._unit_registry.to_si(
            self._read_float(self._x_max.get(), "x max"),
            unit,
        )
        y_min = self._unit_registry.to_si(
            self._read_float(self._y_min.get(), "y min"),
            unit,
        )
        y_max = self._unit_registry.to_si(
            self._read_float(self._y_max.get(), "y max"),
            unit,
        )

        if x_min >= x_max:
            raise ValueError("x min musi być mniejsze od x max.")

        if y_min >= y_max:
            raise ValueError("y min musi być mniejsze od y max.")

        title = self._title.get().strip()

        if not title:
            title = "Rozkład pola elektrostatycznego"

        return PlotViewOptions(
            title=title,
            length_unit=unit,
            x_min=x_min,
            x_max=x_max,
            y_min=y_min,
            y_max=y_max,
        )

    def _build(self) -> None:
        padding = {"padx": 4, "pady": 3}

        self.columnconfigure(1, weight=1)

        ttk.Label(self, text="Tytuł").grid(row=0, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._title).grid(
            row=0,
            column=1,
            columnspan=2,
            sticky="ew",
            **padding,
        )

        ttk.Label(self, text="Jednostka długości").grid(
            row=1,
            column=0,
            sticky="w",
            **padding,
        )
        unit_box = ttk.Combobox(
            self,
            textvariable=self._length_unit,
            values=self._unit_registry.units_for(Quantity.LENGTH),
            width=8,
            state="readonly",
        )
        unit_box.grid(row=1, column=1, columnspan=2, sticky="ew", **padding)
        unit_box.bind("<<ComboboxSelected>>", self._handle_unit_change)

        ttk.Label(
            self,
            textvariable=self._unit_label,
            font=("TkDefaultFont", 9, "bold"),
        ).grid(row=2, column=0, columnspan=3, sticky="w", **padding)

        ttk.Label(self, text="x min").grid(row=3, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._x_min, width=10).grid(
            row=3,
            column=1,
            columnspan=2,
            sticky="ew",
            **padding,
        )

        ttk.Label(self, text="x max").grid(row=4, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._x_max, width=10).grid(
            row=4,
            column=1,
            columnspan=2,
            sticky="ew",
            **padding,
        )

        ttk.Label(self, text="y min").grid(row=5, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._y_min, width=10).grid(
            row=5,
            column=1,
            columnspan=2,
            sticky="ew",
            **padding,
        )

        ttk.Label(self, text="y max").grid(row=6, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._y_max, width=10).grid(
            row=6,
            column=1,
            columnspan=2,
            sticky="ew",
            **padding,
        )

        ttk.Button(
            self,
            text="Odśwież wykres",
            command=self._notify_change,
        ).grid(row=7, column=0, columnspan=3, sticky="ew", **padding)

    def _handle_unit_change(self, event: tk.Event | None = None) -> None:
        old_unit = self._current_length_unit
        new_unit = self._length_unit.get()

        try:
            x_min_si = self._unit_registry.to_si(
                self._read_float(self._x_min.get(), "x min"),
                old_unit,
            )
            x_max_si = self._unit_registry.to_si(
                self._read_float(self._x_max.get(), "x max"),
                old_unit,
            )
            y_min_si = self._unit_registry.to_si(
                self._read_float(self._y_min.get(), "y min"),
                old_unit,
            )
            y_max_si = self._unit_registry.to_si(
                self._read_float(self._y_max.get(), "y max"),
                old_unit,
            )
        except ValueError:
            self._current_length_unit = new_unit
            self._unit_label.set(f"Granice osi [{new_unit}]")
            self._notify_change()
            return

        self._x_min.set(self._format_number(self._unit_registry.from_si(x_min_si, new_unit)))
        self._x_max.set(self._format_number(self._unit_registry.from_si(x_max_si, new_unit)))
        self._y_min.set(self._format_number(self._unit_registry.from_si(y_min_si, new_unit)))
        self._y_max.set(self._format_number(self._unit_registry.from_si(y_max_si, new_unit)))

        self._current_length_unit = new_unit
        self._unit_label.set(f"Granice osi [{new_unit}]")
        self._notify_change()

    def _notify_change(self) -> None:
        if self._on_change is not None:
            self._on_change()

    @staticmethod
    def _read_float(value: str, name: str) -> float:
        try:
            return float(value)
        except ValueError as error:
            raise ValueError(f"{name} musi być liczbą.") from error

    @staticmethod
    def _format_number(value: float) -> str:
        return f"{value:.10g}"
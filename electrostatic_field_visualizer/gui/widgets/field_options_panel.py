"""
Field visualization options panel.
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


@dataclass(frozen=True, slots=True)
class FieldViewOptions:
    """
    Options selected in GUI for field and plot visualization.
    """

    show_potential: bool = False
    show_equipotential_lines: bool = False
    show_vectors: bool = False
    normalize_vectors: bool = True
    vector_density: int = 20
    min_distance_from_charges: float = 0.25
    contour_levels: int = 25
    show_charges: bool = True
    show_grid: bool = True
    grid_alpha: float = 0.25

    plot_title: str = "Rozkład pola elektrostatycznego"
    length_unit: str = "m"
    x_min: float = -10.0
    x_max: float = 10.0
    y_min: float = -10.0
    y_max: float = 10.0


class FieldOptionsPanel(ttk.LabelFrame):
    """
    Panel containing field visualization options.
    """

    def __init__(
        self,
        master: tk.Misc,
        settings: AppSettings = DEFAULT_APP_SETTINGS,
        on_change: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(master, text="Widok pola")

        self._on_change = on_change

        self._show_potential = tk.BooleanVar(
            value=settings.potential_plot.show_potential
        )
        self._show_equipotential_lines = tk.BooleanVar(
            value=settings.potential_plot.show_equipotential_lines
        )
        self._show_vectors = tk.BooleanVar(value=settings.vector_field.show_vectors)
        self._normalize_vectors = tk.BooleanVar(
            value=settings.vector_field.normalize_vectors
        )
        self._show_charges = tk.BooleanVar(value=settings.plot.show_charges)
        self._show_grid = tk.BooleanVar(value=settings.plot.show_grid)

        self._vector_density = tk.StringVar(
            value=str(max(1, settings.vector_field.vector_density))
        )
        self._min_distance_from_charges = tk.StringVar(
            value=str(settings.vector_field.min_distance_from_charges)
        )
        self._contour_levels = tk.StringVar(
            value=str(settings.potential_plot.contour_levels)
        )
        self._grid_alpha = tk.StringVar(value=str(settings.plot.grid_alpha))

        self._build()

    def get_options(self) -> FieldViewOptions:
        """
        Return selected visualization options.
        """

        vector_density = self._read_positive_int(
            self._vector_density.get(),
            "Gęstość wektorów",
        )

        min_distance_from_charges = self._read_non_negative_float(
            self._min_distance_from_charges.get(),
            "Minimalna odległość wektorów od ładunku",
        )

        contour_levels = self._read_positive_int(
            self._contour_levels.get(),
            "Liczba poziomic",
        )

        grid_alpha = self._read_float_in_range(
            self._grid_alpha.get(),
            "Przezroczystość siatki",
            minimum=0.0,
            maximum=1.0,
        )

        return FieldViewOptions(
            show_potential=self._show_potential.get(),
            show_equipotential_lines=self._show_equipotential_lines.get(),
            show_vectors=self._show_vectors.get(),
            normalize_vectors=self._normalize_vectors.get(),
            vector_density=vector_density,
            contour_levels=contour_levels,
            show_charges=self._show_charges.get(),
            show_grid=self._show_grid.get(),
            grid_alpha=grid_alpha,
            min_distance_from_charges=min_distance_from_charges,
        )

    def _build(self) -> None:
        padding = {"padx": 4, "pady": 3}

        self.columnconfigure(1, weight=1)

        ttk.Checkbutton(
            self,
            text="Mapa potencjału",
            variable=self._show_potential,
            command=self._notify_change,
        ).grid(row=0, column=0, columnspan=2, sticky="w", **padding)

        ttk.Checkbutton(
            self,
            text="Linie ekwipotencjalne",
            variable=self._show_equipotential_lines,
            command=self._notify_change,
        ).grid(row=1, column=0, columnspan=2, sticky="w", **padding)

        ttk.Checkbutton(
            self,
            text="Wektory pola",
            variable=self._show_vectors,
            command=self._notify_change,
        ).grid(row=2, column=0, columnspan=2, sticky="w", **padding)

        ttk.Checkbutton(
            self,
            text="Normalizuj wektory",
            variable=self._normalize_vectors,
            command=self._notify_change,
        ).grid(row=3, column=0, columnspan=2, sticky="w", **padding)

        ttk.Checkbutton(
            self,
            text="Pokaż ładunki",
            variable=self._show_charges,
            command=self._notify_change,
        ).grid(row=4, column=0, columnspan=2, sticky="w", **padding)

        ttk.Checkbutton(
            self,
            text="Siatka",
            variable=self._show_grid,
            command=self._notify_change,
        ).grid(row=5, column=0, columnspan=2, sticky="w", **padding)

        ttk.Label(self, text="Przezroczystość siatki").grid(
            row=6,
            column=0,
            sticky="w",
            **padding,
        )
        ttk.Entry(self, textvariable=self._grid_alpha, width=8).grid(
            row=6,
            column=1,
            sticky="ew",
            **padding,
        )

        ttk.Label(self, text="Gęstość wektorów").grid(
            row=7,
            column=0,
            sticky="w",
            **padding,
        )
        ttk.Entry(self, textvariable=self._vector_density, width=8).grid(
            row=7,
            column=1,
            sticky="ew",
            **padding,
        )

        ttk.Label(self, text="Min. odległość od ładunku [m]").grid(
            row=8,
            column=0,
            sticky="w",
            **padding,
        )
        ttk.Entry(self, textvariable=self._min_distance_from_charges, width=8).grid(
            row=8,
            column=1,
            sticky="ew",
            **padding,
        )

        ttk.Label(self, text="Liczba poziomic").grid(
            row=9,
            column=0,
            sticky="w",
            **padding,
        )
        ttk.Entry(self, textvariable=self._contour_levels, width=8).grid(
            row=9,
            column=1,
            sticky="ew",
            **padding,
        )

    def _notify_change(self) -> None:
        if self._on_change is not None:
            self._on_change()

    @staticmethod
    def _read_positive_int(value: str, name: str) -> int:
        try:
            result = int(value)
        except ValueError as error:
            raise ValueError(f"{name} musi być liczbą całkowitą.") from error

        if result < 1:
            raise ValueError(f"{name} musi być dodatnia.")

        return result

    @staticmethod
    def _read_non_negative_float(value: str, name: str) -> float:
        try:
            result = float(value)
        except ValueError as error:
            raise ValueError(f"{name} musi być liczbą.") from error

        if result < 0.0:
            raise ValueError(f"{name} nie może być ujemna.")

        return result

    @staticmethod
    def _read_float_in_range(
        value: str,
        name: str,
        minimum: float,
        maximum: float,
    ) -> float:
        try:
            result = float(value)
        except ValueError as error:
            raise ValueError(f"{name} musi być liczbą.") from error

        if not minimum <= result <= maximum:
            raise ValueError(f"{name} musi należeć do przedziału [{minimum}, {maximum}].")

        return result
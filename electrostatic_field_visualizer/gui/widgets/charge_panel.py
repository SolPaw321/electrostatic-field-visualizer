"""
Charge editing panel.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
import tkinter as tk
from tkinter import ttk

from electrostatic_field_visualizer.config.units import (
    DEFAULT_UNIT_REGISTRY,
    Quantity,
    UnitRegistry,
)
from electrostatic_field_visualizer.domain.charge import Charge


class ChargePanel(ttk.LabelFrame):
    """
    Panel responsible for creating, listing and removing source charges.
    """

    def __init__(
        self,
        master: tk.Misc,
        on_add_charge: Callable[[Charge], None],
        on_remove_charge: Callable[[int], None],
        on_clear_charges: Callable[[], None],
        unit_registry: UnitRegistry = DEFAULT_UNIT_REGISTRY,
    ) -> None:
        super().__init__(master, text="Ładunki źródłowe")

        self._on_add_charge = on_add_charge
        self._on_remove_charge = on_remove_charge
        self._on_clear_charges = on_clear_charges
        self._unit_registry = unit_registry

        self._q_value = tk.StringVar(value="1.0")
        self._q_unit = tk.StringVar(value="nC")
        self._x_value = tk.StringVar(value="0.0")
        self._y_value = tk.StringVar(value="0.0")
        self._position_unit = tk.StringVar(value="m")
        self._label = tk.StringVar(value="")

        self._listbox: tk.Listbox | None = None

        self._build()

    def set_charges(self, charges: Sequence[Charge]) -> None:
        """
        Replace listbox content with current charge list.
        """

        if self._listbox is None:
            return

        self._listbox.delete(0, tk.END)

        for index, charge in enumerate(charges):
            label = charge.label or f"Q{index + 1}"
            self._listbox.insert(
                tk.END,
                f"{index + 1}. {label}: q={charge.q:.4e} C, "
                f"x={charge.x:.4g} m, y={charge.y:.4g} m",
            )

    def _build(self) -> None:
        padding = {"padx": 4, "pady": 3}
        self.columnconfigure(1, weight=1)

        ttk.Label(self, text="q").grid(row=0, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._q_value, width=10).grid(
            row=0,
            column=1,
            sticky="ew",
            **padding,
        )
        ttk.Combobox(
            self,
            textvariable=self._q_unit,
            values=self._unit_registry.units_for(Quantity.CHARGE),
            width=6,
            state="readonly",
        ).grid(row=0, column=2, sticky="ew", **padding)

        ttk.Label(self, text="x").grid(row=1, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._x_value, width=10).grid(
            row=1,
            column=1,
            sticky="ew",
            **padding,
        )

        ttk.Label(self, text="y").grid(row=2, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._y_value, width=10).grid(
            row=2,
            column=1,
            sticky="ew",
            **padding,
        )

        ttk.Combobox(
            self,
            textvariable=self._position_unit,
            values=self._unit_registry.units_for(Quantity.LENGTH),
            width=6,
            state="readonly",
        ).grid(row=1, column=2, rowspan=2, sticky="ew", **padding)

        ttk.Label(self, text="Etykieta").grid(row=3, column=0, sticky="w", **padding)
        ttk.Entry(self, textvariable=self._label).grid(
            row=3,
            column=1,
            columnspan=2,
            sticky="ew",
            **padding,
        )

        ttk.Button(
            self,
            text="Dodaj ładunek",
            command=self._handle_add,
        ).grid(row=4, column=0, columnspan=3, sticky="ew", **padding)

        self._listbox = tk.Listbox(self, height=7)
        self._listbox.grid(row=5, column=0, columnspan=3, sticky="nsew", **padding)

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self._listbox.yview)
        scrollbar.grid(row=5, column=3, sticky="ns")
        self._listbox.configure(yscrollcommand=scrollbar.set)

        ttk.Button(
            self,
            text="Usuń zaznaczony",
            command=self._handle_remove,
        ).grid(row=6, column=0, columnspan=3, sticky="ew", **padding)

        ttk.Button(
            self,
            text="Wyczyść wszystkie",
            command=self._on_clear_charges,
        ).grid(row=7, column=0, columnspan=3, sticky="ew", **padding)

        self.rowconfigure(5, weight=1)

    def _handle_add(self) -> None:
        q = self._read_float(self._q_value.get(), "q")
        x = self._read_float(self._x_value.get(), "x")
        y = self._read_float(self._y_value.get(), "y")

        q_si = self._unit_registry.to_si(q, self._q_unit.get())
        x_si = self._unit_registry.to_si(x, self._position_unit.get())
        y_si = self._unit_registry.to_si(y, self._position_unit.get())

        charge = Charge(
            q=q_si,
            x=x_si,
            y=y_si,
            label=self._label.get().strip(),
        )

        self._on_add_charge(charge)

    def _handle_remove(self) -> None:
        if self._listbox is None:
            return

        selection = self._listbox.curselection()

        if not selection:
            raise ValueError("Nie zaznaczono ładunku do usunięcia.")

        self._on_remove_charge(int(selection[0]))

    @staticmethod
    def _read_float(value: str, name: str) -> float:
        try:
            return float(value)
        except ValueError as error:
            raise ValueError(f"{name} musi być liczbą.") from error
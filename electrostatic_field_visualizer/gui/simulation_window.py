"""
Separate simulation result window.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.gui.widgets.field_options_panel import (
    FieldViewOptions,
)
from electrostatic_field_visualizer.gui.widgets.plot_canvas import PlotCanvas
from electrostatic_field_visualizer.numerics.integrators import IntegrationResult
from electrostatic_field_visualizer.numerics.solvers import StaticFieldSolution


class SimulationWindow(tk.Toplevel):
    """
    Window presenting test particle trajectory.
    """

    def __init__(
        self,
        master: tk.Misc,
        solution: StaticFieldSolution,
        charge_system: ChargeSystem,
        options: FieldViewOptions,
        result: IntegrationResult,
        initial_particle: TestParticle | None = None,
    ) -> None:
        super().__init__(master)

        self.title("Symulacja ruchu ładunku próbnego")
        self.geometry("900x700")

        self._plot_canvas = PlotCanvas(self)
        self._plot_canvas.pack(fill="both", expand=True)

        info = ttk.Label(
            self,
            text=self._build_info_text(result),
            anchor="w",
        )
        info.pack(fill="x", padx=6, pady=4)

        self._plot_canvas.draw_scene(
            solution=solution,
            charge_system=charge_system,
            options=options,
            test_particle=initial_particle,
            trajectory=result,
        )

    @staticmethod
    def _build_info_text(result: IntegrationResult) -> str:
        if result.steps == 0:
            return "Brak danych symulacji."

        return (
            f"Liczba kroków: {result.steps} | "
            f"czas końcowy: {result.time[-1]:.6g} s | "
            f"x końcowe: {result.x[-1]:.6g} m | "
            f"y końcowe: {result.y[-1]:.6g} m"
        )
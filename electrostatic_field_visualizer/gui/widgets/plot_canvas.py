"""
Matplotlib canvas embedded in Tkinter.
"""

from __future__ import annotations

from pathlib import Path
import tkinter as tk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.colorbar import Colorbar
from matplotlib.figure import Figure

from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.gui.widgets.field_options_panel import (
    FieldViewOptions,
)
from electrostatic_field_visualizer.numerics.integrators import IntegrationResult
from electrostatic_field_visualizer.numerics.solvers import StaticFieldSolution
from electrostatic_field_visualizer.config.units import DEFAULT_UNIT_REGISTRY

class PlotCanvas(tk.Frame):
    """
    Tkinter frame containing a Matplotlib figure.
    """

    def __init__(
        self,
        master: tk.Misc,
        width: float = 7.0,
        height: float = 6.0,
        dpi: int = 100,
    ) -> None:
        super().__init__(master)

        self.figure = Figure(figsize=(width, height), dpi=dpi)
        self.ax = self.figure.add_subplot(111)

        self._canvas = FigureCanvasTkAgg(self.figure, master=self)
        self._canvas_widget = self._canvas.get_tk_widget()
        self._canvas_widget.pack(side="top", fill="both", expand=True)

        self._toolbar = NavigationToolbar2Tk(self._canvas, self)
        self._toolbar.update()

        self._colorbar: Colorbar | None = None

        self.clear()

    def clear(self) -> None:
        """
        Clear plot.
        """

        self._remove_colorbar()
        self.ax.clear()
        self.ax.set_title("Electrostatic field")
        self.ax.set_xlabel("x [m]")
        self.ax.set_ylabel("y [m]")
        self.ax.set_aspect("equal", adjustable="box")
        self.ax.grid(True, alpha=0.25)
        self._canvas.draw_idle()

    def draw_scene(
        self,
        solution: StaticFieldSolution,
        charge_system: ChargeSystem,
        options: FieldViewOptions,
        test_particle: TestParticle | None = None,
        trajectory: IntegrationResult | None = None,
    ) -> None:
        """
        Draw complete scene.
        """

        if not isinstance(solution, StaticFieldSolution):
            raise TypeError("solution must be an instance of StaticFieldSolution.")

        if not isinstance(charge_system, ChargeSystem):
            raise TypeError("charge_system must be an instance of ChargeSystem.")

        if not isinstance(options, FieldViewOptions):
            raise TypeError("options must be an instance of FieldViewOptions.")

        self._remove_colorbar()
        self.ax.clear()

        if options.show_potential and solution.potential is not None:
            self._draw_potential(solution, options)

        if options.show_equipotential_lines and solution.potential is not None:
            self._draw_equipotential_lines(solution, options)

        if options.show_vectors and solution.electric_field is not None:
            self._draw_vectors(solution, charge_system, options)

        if options.show_charges:
            self._draw_charges(charge_system, options)

        if test_particle is not None:
            self._draw_test_particle(test_particle, options)

        if trajectory is not None:
            self._draw_trajectory(trajectory, options)

        self._format_axes(solution=solution, options=options)
        self._canvas.draw_idle()

    def save_figure(
        self,
        path: str | Path,
        dpi: int = 300,
    ) -> Path:
        """
        Save current figure.
        """

        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        self.figure.savefig(output_path, dpi=dpi, bbox_inches="tight")

        return output_path

    @staticmethod
    def _vector_distance_mask(
            x,
            y,
            charge_system: ChargeSystem,
            min_distance: float,
    ):
        """
        Return mask selecting only points far enough from every source charge.

        Coordinates and min_distance are expressed in SI units, i.e. meters.
        """

        if min_distance <= 0.0:
            return np.ones_like(x, dtype=bool)

        min_distance_squared = min_distance ** 2
        mask = np.ones_like(x, dtype=bool)

        for charge in charge_system:
            distance_squared = (x - charge.x) ** 2 + (y - charge.y) ** 2
            mask &= distance_squared >= min_distance_squared

        return mask

    def _draw_potential(
        self,
        solution: StaticFieldSolution,
        options: FieldViewOptions,
    ) -> None:
        potential = solution.potential

        if potential is None:
            return

        values = np.ma.masked_invalid(potential.values)

        contour = self.ax.contourf(
            self._to_display(potential.x, options),
            self._to_display(potential.y, options),
            values,
            levels=options.contour_levels,
            cmap="coolwarm",
            alpha=0.85,
        )

        self._colorbar = self.figure.colorbar(contour, ax=self.ax)
        self._colorbar.set_label("V [V]")

    def _draw_equipotential_lines(
        self,
        solution: StaticFieldSolution,
        options: FieldViewOptions,
    ) -> None:
        potential = solution.potential

        if potential is None:
            return

        values = np.ma.masked_invalid(potential.values)

        self.ax.contour(
            self._to_display(potential.x, options),
            self._to_display(potential.y, options),
            values,
            levels=options.contour_levels,
            colors="black",
            linewidths=0.5,
            alpha=0.55,
        )

    def _draw_vectors(
            self,
            solution: StaticFieldSolution,
            charge_system: ChargeSystem,
            options: FieldViewOptions,
    ) -> None:
        field = solution.electric_field

        if field is None:
            return

        target_vectors_per_axis = max(1, options.vector_density)
        rows, cols = field.x.shape

        stride_x = max(1, cols // target_vectors_per_axis)
        stride_y = max(1, rows // target_vectors_per_axis)

        x_si = field.x[::stride_y, ::stride_x]
        y_si = field.y[::stride_y, ::stride_x]
        ex = field.ex[::stride_y, ::stride_x]
        ey = field.ey[::stride_y, ::stride_x]

        if options.normalize_vectors:
            magnitude = np.hypot(ex, ey)
            denominator = np.where(magnitude > 1.0e-30, magnitude, 1.0)
            ex = np.where(magnitude > 1.0e-30, ex / denominator, 0.0)
            ey = np.where(magnitude > 1.0e-30, ey / denominator, 0.0)

        finite_mask = np.isfinite(x_si) & np.isfinite(y_si) & np.isfinite(ex) & np.isfinite(ey)

        distance_mask = self._vector_distance_mask(
            x=x_si,
            y=y_si,
            charge_system=charge_system,
            min_distance=options.min_distance_from_charges,
        )

        mask = finite_mask & distance_mask

        if not np.any(mask):
            return

        x = self._to_display(x_si, options)
        y = self._to_display(y_si, options)

        self.ax.quiver(
            x[mask],
            y[mask],
            ex[mask],
            ey[mask],
            color="black",
            alpha=0.8,
            pivot="middle",
            angles="xy",
            scale_units="xy",
            scale=None,
            width=0.003,
        )

    def _draw_charges(self,
                      charge_system: ChargeSystem,
                      options: FieldViewOptions
                      ) -> None:
        for index, charge in enumerate(charge_system):
            if charge.q > 0:
                color = "red"
            elif charge.q < 0:
                color = "blue"
            else:
                color = "gold"

            x = self._to_display(charge.x, options)
            y = self._to_display(charge.y, options)
            label_offset = self._to_display(0.15, options)

            self.ax.scatter(
                [x],
                [y],
                s=100,
                marker="o",
                color=color,
                edgecolors="black",
                linewidths=0.8,
                zorder=10,
            )

            label = charge.label or f"Q{index + 1}"
            self.ax.text(
                x + label_offset,
                y + label_offset,
                label,
                fontsize=9,
                zorder=11,
            )

    def _draw_test_particle(self,
                        particle: TestParticle,
                        options: FieldViewOptions
                        ) -> None:
        self.ax.scatter(
            [self._to_display(particle.x, options)],
            [self._to_display(particle.y, options)],
            s=80,
            marker="x",
            color="black",
            linewidths=1.5,
            zorder=12,
            label="ładunek próbny",
        )

    def _draw_trajectory(self,
                        trajectory: IntegrationResult,
                        options: FieldViewOptions
                        ) -> None:
        finite_mask = np.isfinite(trajectory.x) & np.isfinite(trajectory.y)

        x = self._to_display(trajectory.x[finite_mask], options)
        y = self._to_display(trajectory.y[finite_mask], options)

        if x.size == 0:
            return

        self.ax.plot(
            x,
            y,
            color="black",
            linewidth=1.5,
            label="trajektoria",
        )

        self.ax.scatter(
            [x[0]],
            [y[0]],
            s=60,
            marker="o",
            color="black",
            zorder=12,
        )

        self.ax.scatter(
            [x[-1]],
            [y[-1]],
            s=70,
            marker="x",
            color="black",
            zorder=12,
        )

    def _format_axes(
            self,
            solution: StaticFieldSolution,
            options: FieldViewOptions,
    ) -> None:
        unit = options.length_unit

        self.ax.set_title(options.plot_title)
        self.ax.set_xlabel(f"x [{unit}]")
        self.ax.set_ylabel(f"y [{unit}]")

        self.ax.set_xlim(
            self._to_display(solution.grid.x_min, options),
            self._to_display(solution.grid.x_max, options),
        )
        self.ax.set_ylim(
            self._to_display(solution.grid.y_min, options),
            self._to_display(solution.grid.y_max, options),
        )

        self.ax.set_aspect("equal", adjustable="box")

        if options.show_grid:
            self.ax.grid(True, alpha=options.grid_alpha)

    def _to_display(
            self,
            value,
            options: FieldViewOptions,
    ):
        return DEFAULT_UNIT_REGISTRY.from_si(value, options.length_unit)

    def _remove_colorbar(self) -> None:
        if self._colorbar is not None:
            self._colorbar.remove()
            self._colorbar = None
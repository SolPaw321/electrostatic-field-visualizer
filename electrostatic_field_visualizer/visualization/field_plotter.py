"""
High-level electrostatic plotter.

This module combines lower-level plotters for potential, electric field
vectors, charges and trajectories. It does not depend on Tkinter and it avoids
importing numerical solvers directly, so it can plot any solution-like object
that exposes ``potential`` and ``electric_field`` attributes.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from matplotlib.axes import Axes
from matplotlib.collections import PathCollection
from matplotlib.figure import Figure

from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.field import ElectricField
from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.visualization.plot_config import (
    PlotConfig,
    apply_plot_config,
)
from electrostatic_field_visualizer.visualization.potential_plotter import (
    PotentialPlotter,
)
from electrostatic_field_visualizer.visualization.styles import (
    DEFAULT_VISUALIZATION_STYLE,
    VisualizationStyle,
)
from electrostatic_field_visualizer.visualization.trajectory_plotter import (
    TrajectoryLike,
    TrajectoryPlotter,
)
from electrostatic_field_visualizer.visualization.vector_plotter import (
    VectorFieldPlotter,
)


class StaticSolutionLike(Protocol):
    """
    Protocol for static field solution-like objects.
    """

    potential: Potential | None
    electric_field: ElectricField | None


@dataclass(frozen=True, slots=True)
class ElectrostaticPlotter:
    """
    High-level plotter for electrostatic field visualization.
    """

    style: VisualizationStyle = DEFAULT_VISUALIZATION_STYLE
    config: PlotConfig = PlotConfig()

    def plot_charges(
        self,
        ax: Axes,
        charge_system: ChargeSystem,
        clear: bool = False,
    ) -> list[PathCollection]:
        """
        Draw source charges.
        """

        if not isinstance(charge_system, ChargeSystem):
            raise TypeError("charge_system must be an instance of ChargeSystem.")

        if clear:
            ax.clear()

        artists: list[PathCollection] = []
        charge_style = self.style.charges

        for index, charge in enumerate(charge_system):
            artist = ax.scatter(
                [charge.x],
                [charge.y],
                s=charge_style.marker_size,
                marker=charge_style.marker,
                color=charge_style.color_for(charge),
                edgecolors=charge_style.edge_color,
                linewidths=charge_style.line_width,
                alpha=charge_style.alpha,
                zorder=10,
            )
            artists.append(artist)

            if charge_style.show_labels:
                label = charge.label or f"Q{index + 1}"
                ax.text(
                    charge.x + charge_style.label_offset_x,
                    charge.y + charge_style.label_offset_y,
                    label,
                    fontsize=charge_style.label_font_size,
                    zorder=11,
                )

        apply_plot_config(ax, self.config)
        return artists

    def plot_potential(
        self,
        ax: Axes,
        potential: Potential,
        filled: bool = True,
        lines: bool = True,
        add_colorbar: bool = True,
        clear: bool = False,
    ) -> None:
        """
        Draw electric potential map.
        """

        PotentialPlotter(
            style=self.style.potential,
            config=self.config,
        ).plot(
            ax=ax,
            potential=potential,
            filled=filled,
            lines=lines,
            add_colorbar=add_colorbar,
            clear=clear,
        )

    def plot_vectors(
        self,
        ax: Axes,
        field: ElectricField,
        density: int = 1,
        normalize: bool = False,
        clear: bool = False,
    ) -> None:
        """
        Draw electric field vectors.
        """

        VectorFieldPlotter(
            style=self.style.vectors,
            config=self.config,
        ).plot(
            ax=ax,
            field=field,
            density=density,
            normalize=normalize,
            clear=clear,
        )

    def plot_trajectory(
        self,
        ax: Axes,
        result: TrajectoryLike,
        clear: bool = False,
    ) -> None:
        """
        Draw test particle trajectory.
        """

        TrajectoryPlotter(
            style=self.style.trajectory,
            config=self.config,
        ).plot_result(ax=ax, result=result, clear=clear)

    def plot_test_particle(
        self,
        ax: Axes,
        particle: TestParticle,
        clear: bool = False,
    ) -> None:
        """
        Draw test particle position.
        """

        TrajectoryPlotter(
            style=self.style.trajectory,
            config=self.config,
        ).plot_particle_preview(ax=ax, particle=particle, clear=clear)

    def plot_solution(
        self,
        ax: Axes,
        solution: StaticSolutionLike,
        charge_system: ChargeSystem | None = None,
        trajectory: TrajectoryLike | None = None,
        test_particle: TestParticle | None = None,
        show_potential: bool = True,
        show_potential_lines: bool = True,
        show_vectors: bool = True,
        vector_density: int = 1,
        normalize_vectors: bool = False,
        add_colorbar: bool = True,
        clear: bool = True,
    ) -> Axes:
        """
        Draw a complete static field solution.
        """

        if not hasattr(solution, "potential") or not hasattr(solution, "electric_field"):
            raise TypeError(
                "solution must expose potential and electric_field attributes."
            )

        if clear:
            ax.clear()

        potential = solution.potential
        electric_field = solution.electric_field

        if show_potential and potential is not None:
            self.plot_potential(
                ax=ax,
                potential=potential,
                filled=True,
                lines=show_potential_lines,
                add_colorbar=add_colorbar,
                clear=False,
            )

        if show_vectors and electric_field is not None:
            self.plot_vectors(
                ax=ax,
                field=electric_field,
                density=vector_density,
                normalize=normalize_vectors,
                clear=False,
            )

        if charge_system is not None:
            self.plot_charges(ax=ax, charge_system=charge_system, clear=False)

        if trajectory is not None:
            self.plot_trajectory(ax=ax, result=trajectory, clear=False)

        if test_particle is not None:
            self.plot_test_particle(ax=ax, particle=test_particle, clear=False)

        apply_plot_config(ax, self.config)
        return ax

    def save_figure(
        self,
        fig: Figure,
        path: str | Path,
        dpi: int = 300,
        bbox_inches: str = "tight",
    ) -> Path:
        """
        Save Matplotlib figure to file.
        """

        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, dpi=dpi, bbox_inches=bbox_inches)
        return output_path
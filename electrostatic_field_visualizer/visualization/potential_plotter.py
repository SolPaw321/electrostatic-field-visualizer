"""
Potential plotting utilities.

This module draws potential maps and equipotential lines on existing Matplotlib
axes. It does not create GUI windows.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from matplotlib.axes import Axes
from matplotlib.colorbar import Colorbar
from matplotlib.contour import QuadContourSet

from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.visualization.plot_config import (
    PlotConfig,
    apply_plot_config,
)
from electrostatic_field_visualizer.visualization.styles import (
    DEFAULT_VISUALIZATION_STYLE,
    PotentialStyle,
)


@dataclass(frozen=True, slots=True)
class PotentialPlotter:
    """
    Plotter responsible for electric potential visualization.
    """

    style: PotentialStyle = DEFAULT_VISUALIZATION_STYLE.potential
    config: PlotConfig = PlotConfig()

    def plot_filled(
        self,
        ax: Axes,
        potential: Potential,
        levels: int | Sequence[float] | None = None,
        add_colorbar: bool = True,
        clear: bool = False,
    ) -> QuadContourSet:
        """
        Draw filled potential contours.
        """

        _validate_potential(potential)

        if clear:
            ax.clear()

        selected_levels = self._resolve_levels(potential, levels)
        values = _masked_values(potential.values)

        contour_set = ax.contourf(
            potential.x,
            potential.y,
            values,
            levels=selected_levels,
            cmap=self.style.filled_colormap,
            alpha=self.style.filled_alpha,
        )

        if add_colorbar:
            self.add_colorbar(ax, contour_set)

        apply_plot_config(ax, self.config)
        return contour_set

    def plot_lines(
        self,
        ax: Axes,
        potential: Potential,
        levels: int | Sequence[float] | None = None,
        add_labels: bool = False,
        clear: bool = False,
    ) -> QuadContourSet:
        """
        Draw equipotential lines.
        """

        _validate_potential(potential)

        if clear:
            ax.clear()

        selected_levels = self._resolve_levels(potential, levels)
        values = _masked_values(potential.values)

        contour_kwargs: dict[str, object] = {
            "levels": selected_levels,
            "linewidths": self.style.contour_line_width,
        }

        if self.style.contour_color is None:
            contour_kwargs["cmap"] = self.style.line_colormap
        else:
            contour_kwargs["colors"] = self.style.contour_color

        contour_set = ax.contour(
            potential.x,
            potential.y,
            values,
            **contour_kwargs,
        )

        if add_labels:
            ax.clabel(contour_set, inline=True, fontsize=8)

        apply_plot_config(ax, self.config)
        return contour_set

    def plot(
        self,
        ax: Axes,
        potential: Potential,
        levels: int | Sequence[float] | None = None,
        filled: bool = True,
        lines: bool = True,
        add_colorbar: bool = True,
        clear: bool = False,
    ) -> tuple[QuadContourSet | None, QuadContourSet | None]:
        """
        Draw potential map and optionally equipotential lines.
        """

        filled_set: QuadContourSet | None = None
        lines_set: QuadContourSet | None = None

        if clear:
            ax.clear()

        if filled:
            filled_set = self.plot_filled(
                ax=ax,
                potential=potential,
                levels=levels,
                add_colorbar=add_colorbar,
                clear=False,
            )

        if lines:
            lines_set = self.plot_lines(
                ax=ax,
                potential=potential,
                levels=levels,
                add_labels=False,
                clear=False,
            )

        apply_plot_config(ax, self.config)
        return filled_set, lines_set

    def add_colorbar(
        self,
        ax: Axes,
        contour_set: QuadContourSet,
    ) -> Colorbar:
        """
        Add colorbar for a contour set.
        """

        colorbar = ax.figure.colorbar(contour_set, ax=ax)
        colorbar.set_label(self.style.colorbar_label)

        return colorbar

    @staticmethod
    def _resolve_levels(
        potential: Potential,
        levels: int | Sequence[float] | None,
    ) -> int | Sequence[float]:
        if levels is not None:
            return levels

        values = potential.values[np.isfinite(potential.values)]

        if values.size == 0:
            return 10

        return 25


def _validate_potential(potential: Potential) -> None:
    if not isinstance(potential, Potential):
        raise TypeError("potential must be an instance of Potential.")


def _masked_values(values: np.ndarray) -> np.ma.MaskedArray:
    return np.ma.masked_invalid(np.asarray(values, dtype=np.float64))
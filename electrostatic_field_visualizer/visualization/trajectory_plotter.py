"""
Trajectory plotting utilities.

This module intentionally does not import numerical integrators directly. A
trajectory can be any object exposing one-dimensional ``x`` and ``y`` arrays.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np
from matplotlib.axes import Axes
from matplotlib.collections import PathCollection
from matplotlib.lines import Line2D

from electrostatic_field_visualizer.domain.test_particle import TestParticle
from electrostatic_field_visualizer.visualization.plot_config import (
    PlotConfig,
    apply_plot_config,
)
from electrostatic_field_visualizer.visualization.styles import (
    DEFAULT_VISUALIZATION_STYLE,
    TrajectoryStyle,
)


class TrajectoryLike(Protocol):
    """
    Protocol for trajectory-like objects.
    """

    x: object
    y: object


@dataclass(frozen=True, slots=True)
class TrajectoryPlotter:
    """
    Plotter responsible for test particle trajectories.
    """

    style: TrajectoryStyle = DEFAULT_VISUALIZATION_STYLE.trajectory
    config: PlotConfig = PlotConfig()

    def plot_result(
        self,
        ax: Axes,
        result: TrajectoryLike,
        clear: bool = False,
    ) -> Line2D:
        """
        Draw trajectory from a trajectory-like object.

        The object should expose attributes:

            result.x
            result.y
        """

        if not hasattr(result, "x") or not hasattr(result, "y"):
            raise TypeError("result must expose x and y attributes.")

        return self.plot_xy(
            ax=ax,
            x=np.asarray(result.x, dtype=np.float64),
            y=np.asarray(result.y, dtype=np.float64),
            clear=clear,
        )

    def plot_xy(
        self,
        ax: Axes,
        x: object,
        y: object,
        clear: bool = False,
    ) -> Line2D:
        """
        Draw trajectory from x and y arrays.
        """

        x_array = np.asarray(x, dtype=np.float64)
        y_array = np.asarray(y, dtype=np.float64)

        if x_array.shape != y_array.shape:
            raise ValueError(
                f"x and y must have the same shape. "
                f"Got {x_array.shape} and {y_array.shape}."
            )

        if x_array.ndim != 1:
            raise ValueError("x and y must be one-dimensional arrays.")

        if clear:
            ax.clear()

        finite_mask = np.isfinite(x_array) & np.isfinite(y_array)
        x_plot = x_array[finite_mask]
        y_plot = y_array[finite_mask]

        (line,) = ax.plot(
            x_plot,
            y_plot,
            linestyle=self.style.line_style,
            linewidth=self.style.line_width,
            color=self.style.color,
            alpha=self.style.alpha,
            label=self.style.label,
        )

        if x_plot.size > 0:
            if self.style.show_start:
                ax.scatter(
                    [x_plot[0]],
                    [y_plot[0]],
                    marker=self.style.start_marker,
                    s=self.style.marker_size,
                    color=self.style.color,
                    label="trajectory start",
                )

            if self.style.show_end:
                ax.scatter(
                    [x_plot[-1]],
                    [y_plot[-1]],
                    marker=self.style.end_marker,
                    s=self.style.marker_size,
                    color=self.style.color,
                    label="trajectory end",
                )

        apply_plot_config(ax, self.config)
        return line

    def plot_particle_preview(
        self,
        ax: Axes,
        particle: TestParticle,
        clear: bool = False,
    ) -> PathCollection:
        """
        Draw current or initial test particle position.
        """

        if not isinstance(particle, TestParticle):
            raise TypeError("particle must be an instance of TestParticle.")

        if clear:
            ax.clear()

        scatter = ax.scatter(
            [particle.x],
            [particle.y],
            marker=self.style.start_marker,
            s=self.style.marker_size,
            color=self.style.color,
            label=particle.label or "test particle",
        )

        apply_plot_config(ax, self.config)
        return scatter
"""
Plot configuration objects and helpers.

This module contains Matplotlib plot configuration data and helper functions
for applying this configuration to axes.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from matplotlib.axes import Axes

from electrostatic_field_visualizer.config.settings import (
    AppSettings,
    AxisLimits,
    DEFAULT_APP_SETTINGS,
)


@dataclass(frozen=True, slots=True)
class PlotConfig:
    """
    General Matplotlib plot configuration.
    """

    axis_limits: AxisLimits = field(default_factory=AxisLimits)
    title: str = "Electrostatic field"
    x_label: str = "x [m]"
    y_label: str = "y [m]"
    show_grid: bool = True
    equal_aspect: bool = True

    @classmethod
    def from_settings(
        cls,
        settings: AppSettings = DEFAULT_APP_SETTINGS,
    ) -> PlotConfig:
        """
        Create plot configuration from application settings.
        """

        if not isinstance(settings, AppSettings):
            raise TypeError("settings must be an instance of AppSettings.")

        return cls(
            axis_limits=settings.plot.axis_limits,
            show_grid=settings.plot.show_grid,
            equal_aspect=settings.plot.equal_aspect,
        )


def apply_plot_config(
    ax: Axes,
    config: PlotConfig,
) -> Axes:
    """
    Apply plot configuration to Matplotlib axes.
    """

    if not isinstance(config, PlotConfig):
        raise TypeError("config must be an instance of PlotConfig.")

    ax.set_xlim(config.axis_limits.x_min, config.axis_limits.x_max)
    ax.set_ylim(config.axis_limits.y_min, config.axis_limits.y_max)

    ax.set_xlabel(config.x_label)
    ax.set_ylabel(config.y_label)
    ax.set_title(config.title)

    ax.grid(config.show_grid)

    if config.equal_aspect:
        ax.set_aspect("equal", adjustable="box")

    return ax
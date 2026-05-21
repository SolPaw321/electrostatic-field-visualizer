"""
Electric field vector plotting utilities.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from matplotlib.axes import Axes
from matplotlib.quiver import Quiver

from electrostatic_field_visualizer.domain.field import ElectricField
from electrostatic_field_visualizer.visualization.plot_config import (
    PlotConfig,
    apply_plot_config,
)
from electrostatic_field_visualizer.visualization.styles import (
    DEFAULT_VISUALIZATION_STYLE,
    VectorStyle,
)


@dataclass(frozen=True, slots=True)
class VectorFieldPlotter:
    """
    Plotter responsible for electric field vectors.
    """

    style: VectorStyle = DEFAULT_VISUALIZATION_STYLE.vectors
    config: PlotConfig = PlotConfig()

    def plot(
        self,
        ax: Axes,
        field: ElectricField,
        density: int = 1,
        normalize: bool = False,
        clear: bool = False,
    ) -> Quiver:
        """
        Draw electric field vectors with Matplotlib quiver.
        """

        _validate_field(field)

        if density < 1:
            raise ValueError("density must be at least 1.")

        if clear:
            ax.clear()

        selected_field = field.normalized() if normalize else field
        x, y, ex, ey = _downsample_field(selected_field, density=density)

        quiver = ax.quiver(
            x,
            y,
            ex,
            ey,
            color=self.style.color,
            alpha=self.style.alpha,
            pivot=self.style.pivot,
            angles=self.style.angles,
            scale_units=self.style.scale_units,
            scale=self.style.scale,
            width=self.style.width,
            headwidth=self.style.head_width,
            headlength=self.style.head_length,
        )

        apply_plot_config(ax, self.config)

        return quiver


def _downsample_field(
    field: ElectricField,
    density: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    x = field.x[::density, ::density]
    y = field.y[::density, ::density]
    ex = field.ex[::density, ::density]
    ey = field.ey[::density, ::density]

    finite_mask = np.isfinite(ex) & np.isfinite(ey)

    return x[finite_mask], y[finite_mask], ex[finite_mask], ey[finite_mask]


def _validate_field(field: ElectricField) -> None:
    if not isinstance(field, ElectricField):
        raise TypeError("field must be an instance of ElectricField.")
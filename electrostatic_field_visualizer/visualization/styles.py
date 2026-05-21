"""
Visualization styles.

This module contains style objects used by Matplotlib plotters.
It does not perform plotting by itself.
"""

from __future__ import annotations

from dataclasses import dataclass

from electrostatic_field_visualizer.domain.charge import Charge


@dataclass(frozen=True, slots=True)
class ChargeStyle:
    """
    Style used for source charges.
    """

    positive_color: str = "red"
    negative_color: str = "blue"
    neutral_color: str = "gold"
    edge_color: str = "black"
    marker_size: float = 90.0
    marker: str = "o"
    line_width: float = 0.8
    alpha: float = 1.0
    show_labels: bool = True
    label_offset_x: float = 0.15
    label_offset_y: float = 0.15
    label_font_size: int = 9

    def color_for(self, charge: Charge) -> str:
        if not isinstance(charge, Charge):
            raise TypeError("charge must be an instance of Charge.")

        if charge.is_positive:
            return self.positive_color

        if charge.is_negative:
            return self.negative_color

        return self.neutral_color


@dataclass(frozen=True, slots=True)
class PotentialStyle:
    """
    Style used for electric potential maps and equipotential lines.
    """

    filled_colormap: str = "coolwarm"
    line_colormap: str = "coolwarm"
    contour_color: str | None = None
    filled_alpha: float = 0.85
    contour_line_width: float = 0.8
    negative_line_style: str = "dashed"
    positive_line_style: str = "solid"
    zero_line_style: str = "solid"
    colorbar_label: str = "Electric potential V [V]"


@dataclass(frozen=True, slots=True)
class VectorStyle:
    """
    Style used for electric field vectors.
    """

    color: str = "black"
    alpha: float = 0.8
    pivot: str = "middle"
    angles: str = "xy"
    scale_units: str = "xy"
    scale: float | None = None
    width: float = 0.003
    head_width: float = 3.0
    head_length: float = 4.0


@dataclass(frozen=True, slots=True)
class TrajectoryStyle:
    """
    Style used for test particle trajectories.
    """

    color: str = "black"
    line_width: float = 1.5
    line_style: str = "-"
    alpha: float = 1.0
    start_marker: str = "o"
    end_marker: str = "x"
    marker_size: float = 50.0
    show_start: bool = True
    show_end: bool = True
    label: str = "trajectory"


@dataclass(frozen=True, slots=True)
class AxesStyle:
    """
    General axes style.
    """

    title: str = "Electrostatic field"
    x_label: str = "x [m]"
    y_label: str = "y [m]"
    show_grid: bool = True
    grid_alpha: float = 0.25
    equal_aspect: bool = True
    background_color: str = "white"


@dataclass(frozen=True, slots=True)
class VisualizationStyle:
    """
    Complete style bundle for all visualization components.
    """

    axes: AxesStyle = AxesStyle()
    charges: ChargeStyle = ChargeStyle()
    potential: PotentialStyle = PotentialStyle()
    vectors: VectorStyle = VectorStyle()
    trajectory: TrajectoryStyle = TrajectoryStyle()


DEFAULT_VISUALIZATION_STYLE = VisualizationStyle()
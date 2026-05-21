"""
Visualization package for the Electrostatic Field Visualizer.

This package contains Matplotlib-based plotting utilities. It should stay
independent from Tkinter and GUI controllers.
"""

from electrostatic_field_visualizer.visualization.field_plotter import (
    ElectrostaticPlotter,
)
from electrostatic_field_visualizer.visualization.plot_config import (
    PlotConfig,
    apply_plot_config,
)
from electrostatic_field_visualizer.visualization.potential_plotter import (
    PotentialPlotter,
)
from electrostatic_field_visualizer.visualization.styles import (
    AxesStyle,
    ChargeStyle,
    PotentialStyle,
    TrajectoryStyle,
    VectorStyle,
    VisualizationStyle,
    DEFAULT_VISUALIZATION_STYLE,
)
from electrostatic_field_visualizer.visualization.trajectory_plotter import (
    TrajectoryLike,
    TrajectoryPlotter,
)
from electrostatic_field_visualizer.visualization.vector_plotter import (
    VectorFieldPlotter,
)

__all__ = [
    "PlotConfig",
    "apply_plot_config",
    "AxesStyle",
    "ChargeStyle",
    "PotentialStyle",
    "VectorStyle",
    "TrajectoryStyle",
    "VisualizationStyle",
    "DEFAULT_VISUALIZATION_STYLE",
    "PotentialPlotter",
    "VectorFieldPlotter",
    "TrajectoryLike",
    "TrajectoryPlotter",
    "ElectrostaticPlotter",
]
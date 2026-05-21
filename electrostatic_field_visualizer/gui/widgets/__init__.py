"""
GUI widgets package.
"""

from electrostatic_field_visualizer.gui.widgets.charge_panel import ChargePanel
from electrostatic_field_visualizer.gui.widgets.field_options_panel import (
    FieldOptionsPanel,
    FieldViewOptions,
)
from electrostatic_field_visualizer.gui.widgets.plot_canvas import PlotCanvas
from electrostatic_field_visualizer.gui.widgets.simulation_panel import SimulationPanel

from electrostatic_field_visualizer.gui.widgets.plot_settings_panel import (
    PlotSettingsPanel,
    PlotViewOptions,
)

__all__ = [
    "ChargePanel",
    "FieldOptionsPanel",
    "FieldViewOptions",
    "PlotCanvas",
    "SimulationPanel",
    "PlotSettingsPanel",
    "PlotViewOptions",
]
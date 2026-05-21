"""
Import tests.

These tests catch broken __init__.py files and files accidentally overwritten
with code from another module.
"""

from __future__ import annotations

import importlib

import pytest


MODULES_TO_IMPORT = [
    "electrostatic_field_visualizer",
    "electrostatic_field_visualizer.config",
    "electrostatic_field_visualizer.domain",
    "electrostatic_field_visualizer.physics",
    "electrostatic_field_visualizer.numerics",
    "electrostatic_field_visualizer.services",
    "electrostatic_field_visualizer.io",
    "electrostatic_field_visualizer.visualization",
    "electrostatic_field_visualizer.gui.controllers.main_controller",
]


@pytest.mark.parametrize("module_name", MODULES_TO_IMPORT)
def test_module_imports(module_name: str) -> None:
    module = importlib.import_module(module_name)

    assert module is not None


def test_services_public_symbols_exist() -> None:
    from electrostatic_field_visualizer.services import (
        ExportService,
        FieldComputationMode,
        FieldService,
        PotentialService,
        SimulationRun,
        SimulationService,
    )

    assert PotentialService is not None
    assert FieldService is not None
    assert FieldComputationMode is not None
    assert SimulationService is not None
    assert SimulationRun is not None
    assert ExportService is not None


def test_visualization_public_symbols_exist() -> None:
    from electrostatic_field_visualizer.visualization import (
        ElectrostaticPlotter,
        PlotConfig,
        PotentialPlotter,
        VectorFieldPlotter,
    )

    assert PlotConfig is not None
    assert PotentialPlotter is not None
    assert VectorFieldPlotter is not None
    assert ElectrostaticPlotter is not None
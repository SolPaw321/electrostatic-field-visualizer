"""
Tests for Matplotlib visualization layer.

These tests use the Agg backend, so they do not open GUI windows.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from electrostatic_field_visualizer.domain.field import ElectricField
from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.numerics.grid import Grid2D
from electrostatic_field_visualizer.visualization import (
    PlotConfig,
    PotentialPlotter,
    VectorFieldPlotter,
)


def test_plot_config_creation() -> None:
    config = PlotConfig()

    assert config.title == "Electrostatic field"


def test_potential_plotter_draws_without_error(simple_grid: Grid2D) -> None:
    potential = Potential(
        x=simple_grid.x,
        y=simple_grid.y,
        values=simple_grid.x + simple_grid.y,
    )

    fig, ax = plt.subplots()

    plotter = PotentialPlotter()
    filled, lines = plotter.plot(
        ax=ax,
        potential=potential,
        filled=True,
        lines=True,
        add_colorbar=False,
    )

    assert filled is not None
    assert lines is not None

    plt.close(fig)


def test_vector_field_plotter_draws_without_error(simple_grid: Grid2D) -> None:
    field = ElectricField(
        x=simple_grid.x,
        y=simple_grid.y,
        ex=np.ones_like(simple_grid.x),
        ey=np.zeros_like(simple_grid.y),
    )

    fig, ax = plt.subplots()

    plotter = VectorFieldPlotter()
    quiver = plotter.plot(
        ax=ax,
        field=field,
        density=2,
        normalize=True,
    )

    assert quiver is not None

    plt.close(fig)
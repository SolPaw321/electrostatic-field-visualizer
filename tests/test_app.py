"""
Tests for application-level imports.

These tests do not start the Tkinter main loop.
"""

from __future__ import annotations

from electrostatic_field_visualizer.app import ElectrostaticFieldApp, run_app
from electrostatic_field_visualizer.main import main


def test_app_class_exists() -> None:
    app = ElectrostaticFieldApp()

    assert app is not None


def test_run_app_callable_exists() -> None:
    assert callable(run_app)


def test_main_callable_exists() -> None:
    assert callable(main)
"""
Custom exceptions used by the Electrostatic Field Visualizer.

The goal of this module is to provide explicit exception classes instead of
raising only generic ValueError, TypeError or RuntimeError everywhere.

These exceptions should be used mostly in higher-level layers:
- services,
- I/O,
- GUI controllers,
- application startup.

Low-level mathematical validation may still use built-in exceptions when it is
more readable.
"""

from __future__ import annotations


class ElectrostaticFieldVisualizerError(Exception):
    """
    Base exception for all custom project errors.
    """


class ConfigurationError(ElectrostaticFieldVisualizerError):
    """
    Raised when application configuration is invalid.
    """


class ValidationError(ElectrostaticFieldVisualizerError):
    """
    Raised when user-provided or application-provided data is invalid.
    """


class UnitConversionError(ElectrostaticFieldVisualizerError):
    """
    Raised when unit conversion cannot be performed.
    """


class DomainError(ElectrostaticFieldVisualizerError):
    """
    Raised when domain objects are inconsistent or invalid.
    """


class PhysicsError(ElectrostaticFieldVisualizerError):
    """
    Raised when a physical computation cannot be performed.
    """


class NumericalError(ElectrostaticFieldVisualizerError):
    """
    Raised when a numerical computation fails.
    """


class IntegrationError(NumericalError):
    """
    Raised when numerical integration fails.
    """


class SolverError(NumericalError):
    """
    Raised when a high-level numerical solver fails.
    """


class ProjectFileError(ElectrostaticFieldVisualizerError):
    """
    Raised when a project file cannot be loaded, saved or interpreted.
    """


class SerializationError(ProjectFileError):
    """
    Raised when serialization or deserialization fails.
    """


class ExportError(ProjectFileError):
    """
    Raised when exporting data fails.
    """


class VisualizationError(ElectrostaticFieldVisualizerError):
    """
    Raised when plotting or visualization fails.
    """


class GuiError(ElectrostaticFieldVisualizerError):
    """
    Raised when GUI logic fails.
    """
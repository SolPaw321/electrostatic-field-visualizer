"""
Serialization utilities.

This module converts domain and configuration objects to plain Python
dictionaries and reconstructs objects from dictionaries.

It does not read or write files directly.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, fields
from typing import Any

from electrostatic_field_visualizer.config.settings import (
    AppSettings,
    AxisLimits,
    ChargeSettings,
    GridSettings,
    MediumSettings,
    PlotSettings,
    PotentialPlotSettings,
    SimulationSettings,
    TestParticleSettings,
    VectorFieldSettings,
    DEFAULT_APP_SETTINGS,
)
from electrostatic_field_visualizer.domain.charge import Charge
from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.domain.test_particle import TestParticle

PROJECT_NAME = "electrostatic-field-visualizer"
PROJECT_SCHEMA_VERSION = 1

JsonDict = dict[str, Any]


@dataclass(frozen=True, slots=True)
class ProjectMetadata:
    """
    Metadata stored in project files.
    """

    project_name: str = PROJECT_NAME
    schema_version: int = PROJECT_SCHEMA_VERSION


def charge_to_dict(charge: Charge) -> JsonDict:
    """
    Serialize a point charge.
    """

    if not isinstance(charge, Charge):
        raise TypeError("charge must be an instance of Charge.")

    return {
        "q": charge.q,
        "x": charge.x,
        "y": charge.y,
        "label": charge.label,
    }


def charge_from_dict(data: Mapping[str, Any]) -> Charge:
    """
    Deserialize a point charge.
    """

    mapping = _require_mapping(data, "charge")

    return Charge(
        q=_require_number(mapping, "q"),
        x=_require_number(mapping, "x"),
        y=_require_number(mapping, "y"),
        label=str(mapping.get("label", "")),
    )


def charge_system_to_dict(charge_system: ChargeSystem) -> JsonDict:
    """
    Serialize a charge system.
    """

    if not isinstance(charge_system, ChargeSystem):
        raise TypeError("charge_system must be an instance of ChargeSystem.")

    return {
        "max_charges": charge_system.max_charges,
        "charges": [charge_to_dict(charge) for charge in charge_system],
    }


def charge_system_from_dict(data: Mapping[str, Any]) -> ChargeSystem:
    """
    Deserialize a charge system.
    """

    mapping = _require_mapping(data, "charge_system")

    raw_charges = mapping.get("charges", [])
    if not isinstance(raw_charges, list):
        raise TypeError("charge_system['charges'] must be a list.")

    max_charges = mapping.get("max_charges", None)
    if max_charges is not None:
        max_charges = int(max_charges)

    charges = [charge_from_dict(raw_charge) for raw_charge in raw_charges]

    return ChargeSystem(charges=charges, max_charges=max_charges)


def test_particle_to_dict(particle: TestParticle | None) -> JsonDict | None:
    """
    Serialize a test particle.

    ``None`` means that the simulation state does not contain a test particle.
    """

    if particle is None:
        return None

    if not isinstance(particle, TestParticle):
        raise TypeError("particle must be an instance of TestParticle or None.")

    return {
        "q": particle.q,
        "m": particle.m,
        "x": particle.x,
        "y": particle.y,
        "vx": particle.vx,
        "vy": particle.vy,
        "label": particle.label,
    }


def test_particle_from_dict(data: Mapping[str, Any] | None) -> TestParticle | None:
    """
    Deserialize a test particle.
    """

    if data is None:
        return None

    mapping = _require_mapping(data, "test_particle")

    return TestParticle(
        q=_require_number(mapping, "q"),
        m=_require_number(mapping, "m"),
        x=_require_number(mapping, "x"),
        y=_require_number(mapping, "y"),
        vx=float(mapping.get("vx", 0.0)),
        vy=float(mapping.get("vy", 0.0)),
        label=str(mapping.get("label", "")),
    )


def app_settings_to_dict(settings: AppSettings) -> JsonDict:
    """
    Serialize application settings.
    """

    if not isinstance(settings, AppSettings):
        raise TypeError("settings must be an instance of AppSettings.")

    return asdict(settings)


def app_settings_from_dict(data: Mapping[str, Any] | None) -> AppSettings:
    """
    Deserialize application settings.

    Missing sections are filled with default values.
    This makes project files more robust against future extensions.
    """

    if data is None:
        return DEFAULT_APP_SETTINGS

    mapping = _require_mapping(data, "settings")

    default = DEFAULT_APP_SETTINGS

    medium = _dataclass_from_mapping(
        MediumSettings,
        mapping.get("medium", {}),
        default.medium,
    )

    grid = _dataclass_from_mapping(
        GridSettings,
        mapping.get("grid", {}),
        default.grid,
    )

    plot = _plot_settings_from_dict(
        mapping.get("plot", {}),
        default.plot,
    )

    potential_plot = _dataclass_from_mapping(
        PotentialPlotSettings,
        mapping.get("potential_plot", {}),
        default.potential_plot,
    )

    vector_field = _dataclass_from_mapping(
        VectorFieldSettings,
        mapping.get("vector_field", {}),
        default.vector_field,
    )

    charges = _dataclass_from_mapping(
        ChargeSettings,
        mapping.get("charges", {}),
        default.charges,
    )

    test_particle = _dataclass_from_mapping(
        TestParticleSettings,
        mapping.get("test_particle", {}),
        default.test_particle,
    )

    simulation = _dataclass_from_mapping(
        SimulationSettings,
        mapping.get("simulation", {}),
        default.simulation,
    )

    return AppSettings(
        medium=medium,
        grid=grid,
        plot=plot,
        potential_plot=potential_plot,
        vector_field=vector_field,
        charges=charges,
        test_particle=test_particle,
        simulation=simulation,
    )


def simulation_state_to_dict(state: SimulationState) -> JsonDict:
    """
    Serialize simulation state.
    """

    if not isinstance(state, SimulationState):
        raise TypeError("state must be an instance of SimulationState.")

    return {
        "charge_system": charge_system_to_dict(state.charge_system),
        "test_particle": test_particle_to_dict(state.test_particle),
        "settings": app_settings_to_dict(state.settings),
        "time": state.time,
    }


def simulation_state_from_dict(data: Mapping[str, Any]) -> SimulationState:
    """
    Deserialize simulation state.
    """

    mapping = _require_mapping(data, "simulation_state")

    return SimulationState(
        charge_system=charge_system_from_dict(
            _require_mapping(mapping.get("charge_system", {}), "charge_system")
        ),
        test_particle=test_particle_from_dict(mapping.get("test_particle")),
        settings=app_settings_from_dict(mapping.get("settings")),
        time=float(mapping.get("time", 0.0)),
    )


def project_to_dict(state: SimulationState) -> JsonDict:
    """
    Serialize full project file payload.
    """

    return {
        "metadata": asdict(ProjectMetadata()),
        "state": simulation_state_to_dict(state),
    }


def project_from_dict(data: Mapping[str, Any]) -> SimulationState:
    """
    Deserialize full project file payload.
    """

    mapping = _require_mapping(data, "project")

    metadata = _require_mapping(mapping.get("metadata", {}), "metadata")
    schema_version = int(metadata.get("schema_version", PROJECT_SCHEMA_VERSION))

    if schema_version != PROJECT_SCHEMA_VERSION:
        raise ValueError(
            f"Unsupported project schema version: {schema_version}. "
            f"Expected: {PROJECT_SCHEMA_VERSION}."
        )

    state_data = _require_mapping(mapping.get("state", {}), "state")

    return simulation_state_from_dict(state_data)


def _plot_settings_from_dict(
    data: Mapping[str, Any] | None,
    default: PlotSettings,
) -> PlotSettings:
    mapping = dict(asdict(default))

    if data is not None:
        mapping.update(_require_mapping(data, "plot"))

    axis_limits = _dataclass_from_mapping(
        AxisLimits,
        mapping.get("axis_limits", {}),
        default.axis_limits,
    )

    return PlotSettings(
        axis_limits=axis_limits,
        show_grid=bool(mapping.get("show_grid", default.show_grid)),
        equal_aspect=bool(mapping.get("equal_aspect", default.equal_aspect)),
        show_charges=bool(mapping.get("show_charges", default.show_charges)),
        show_test_particle_preview=bool(
            mapping.get(
                "show_test_particle_preview",
                default.show_test_particle_preview,
            )
        ),
    )


def _dataclass_from_mapping[T](
    cls: type[T],
    data: Mapping[str, Any] | None,
    default: T,
) -> T:
    mapping = asdict(default)

    if data is not None:
        mapping.update(_require_mapping(data, cls.__name__))

    allowed_fields = {field.name for field in fields(cls)}

    kwargs = {
        name: mapping[name]
        for name in allowed_fields
        if name in mapping
    }

    return cls(**kwargs)


def _require_mapping(data: Any, name: str) -> Mapping[str, Any]:
    if not isinstance(data, Mapping):
        raise TypeError(f"{name} must be a mapping.")

    return data


def _require_number(data: Mapping[str, Any], key: str) -> float:
    if key not in data:
        raise KeyError(f"Missing required key: {key!r}.")

    return float(data[key])
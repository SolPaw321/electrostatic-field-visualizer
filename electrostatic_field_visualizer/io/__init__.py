"""
I/O package for the Electrostatic Field Visualizer.

This package is responsible for:
- serializing domain objects,
- saving projects,
- loading projects,
- low-level export helpers.

It should stay independent from GUI and plotting.
"""

from electrostatic_field_visualizer.io.exporters import (
    ensure_suffix,
    read_csv_rows,
    read_json,
    write_csv_rows,
    write_json,
)
from electrostatic_field_visualizer.io.project_loader import (
    ProjectLoader,
    load_project,
)
from electrostatic_field_visualizer.io.project_saver import (
    ProjectSaver,
    save_project,
)
from electrostatic_field_visualizer.io.serializers import (
    PROJECT_NAME,
    PROJECT_SCHEMA_VERSION,
    ProjectMetadata,
    app_settings_from_dict,
    app_settings_to_dict,
    charge_from_dict,
    charge_system_from_dict,
    charge_system_to_dict,
    charge_to_dict,
    project_from_dict,
    project_to_dict,
    simulation_state_from_dict,
    simulation_state_to_dict,
    test_particle_from_dict,
    test_particle_to_dict,
)

__all__ = [
    "PROJECT_NAME",
    "PROJECT_SCHEMA_VERSION",
    "ProjectMetadata",
    "charge_to_dict",
    "charge_from_dict",
    "charge_system_to_dict",
    "charge_system_from_dict",
    "test_particle_to_dict",
    "test_particle_from_dict",
    "app_settings_to_dict",
    "app_settings_from_dict",
    "simulation_state_to_dict",
    "simulation_state_from_dict",
    "project_to_dict",
    "project_from_dict",
    "ProjectSaver",
    "save_project",
    "ProjectLoader",
    "load_project",
    "write_json",
    "read_json",
    "write_csv_rows",
    "read_csv_rows",
    "ensure_suffix",
]
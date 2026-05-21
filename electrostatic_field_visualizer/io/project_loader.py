"""
Project loading utilities.

This module reads complete project state from JSON files.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.io.serializers import project_from_dict


@dataclass(frozen=True, slots=True)
class ProjectLoader:
    """
    Load simulation state from project files.
    """

    def load(self, path: str | Path) -> SimulationState:
        """
        Load simulation state from a JSON project file.
        """

        input_path = Path(path)

        if not input_path.exists():
            raise FileNotFoundError(f"Project file does not exist: {input_path}")

        if not input_path.is_file():
            raise IsADirectoryError(f"Path is not a file: {input_path}")

        text = input_path.read_text(encoding="utf-8")

        return self.loads(text)

    def loads(self, text: str) -> SimulationState:
        """
        Load simulation state from a JSON string.
        """

        payload: Any = json.loads(text)

        return project_from_dict(payload)


def load_project(path: str | Path) -> SimulationState:
    """
    Convenience function for loading a project.
    """

    return ProjectLoader().load(path)
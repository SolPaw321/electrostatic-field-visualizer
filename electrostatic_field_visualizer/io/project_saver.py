"""
Project saving utilities.

This module writes complete project state to JSON files.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from electrostatic_field_visualizer.domain.simulation_state import SimulationState
from electrostatic_field_visualizer.io.serializers import project_to_dict


@dataclass(frozen=True, slots=True)
class ProjectSaver:
    """
    Save simulation state to project files.
    """

    indent: int = 2
    ensure_ascii: bool = False

    def save(
        self,
        state: SimulationState,
        path: str | Path,
        overwrite: bool = True,
    ) -> Path:
        """
        Save simulation state to a JSON project file.

        The write operation is atomic: data is first written to a temporary file,
        then moved to the final path.
        """

        if not isinstance(state, SimulationState):
            raise TypeError("state must be an instance of SimulationState.")

        output_path = _prepare_project_path(path)

        if output_path.exists() and not overwrite:
            raise FileExistsError(f"File already exists: {output_path}")

        payload = project_to_dict(state)

        text = json.dumps(
            payload,
            indent=self.indent,
            ensure_ascii=self.ensure_ascii,
        )

        temporary_path = output_path.with_suffix(output_path.suffix + ".tmp")

        temporary_path.write_text(text, encoding="utf-8")
        temporary_path.replace(output_path)

        return output_path

    def dumps(self, state: SimulationState) -> str:
        """
        Serialize simulation state to a JSON string.
        """

        if not isinstance(state, SimulationState):
            raise TypeError("state must be an instance of SimulationState.")

        return json.dumps(
            project_to_dict(state),
            indent=self.indent,
            ensure_ascii=self.ensure_ascii,
        )


def save_project(
    state: SimulationState,
    path: str | Path,
    overwrite: bool = True,
) -> Path:
    """
    Convenience function for saving a project.
    """

    return ProjectSaver().save(
        state=state,
        path=path,
        overwrite=overwrite,
    )


def _prepare_project_path(path: str | Path) -> Path:
    output_path = Path(path)

    if output_path.suffix == "":
        output_path = output_path.with_suffix(".json")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    return output_path
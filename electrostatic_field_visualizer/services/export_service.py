"""
Export service.

This module contains simple file export operations for computed data.
It does not depend on GUI or Matplotlib.

More advanced project saving/loading will be implemented later in the ``io``
package.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from electrostatic_field_visualizer.domain.charge_system import ChargeSystem
from electrostatic_field_visualizer.domain.field import ElectricField
from electrostatic_field_visualizer.domain.potential import Potential
from electrostatic_field_visualizer.numerics.integrators import IntegrationResult
from electrostatic_field_visualizer.numerics.solvers import StaticFieldSolution


@dataclass(frozen=True, slots=True)
class ExportService:
    """
    Service responsible for exporting numerical data to files.
    """

    delimiter: str = ","

    def export_charges_to_csv(
        self,
        charge_system: ChargeSystem,
        path: str | Path,
    ) -> Path:
        """
        Export source charges to CSV.

        Columns
        -------
        index, q, x, y, label
        """

        if not isinstance(charge_system, ChargeSystem):
            raise TypeError("charge_system must be an instance of ChargeSystem.")

        output_path = _prepare_output_path(path)

        with output_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter=self.delimiter)
            writer.writerow(["index", "q", "x", "y", "label"])

            for index, charge in enumerate(charge_system):
                writer.writerow([
                    index,
                    charge.q,
                    charge.x,
                    charge.y,
                    charge.label,
                ])

        return output_path

    def export_potential_to_csv(
        self,
        potential: Potential,
        path: str | Path,
    ) -> Path:
        """
        Export electric potential grid to CSV.

        Columns
        -------
        x, y, potential
        """

        if not isinstance(potential, Potential):
            raise TypeError("potential must be an instance of Potential.")

        output_path = _prepare_output_path(path)

        with output_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter=self.delimiter)
            writer.writerow(["x", "y", "potential"])

            for x, y, value in zip(
                potential.x.ravel(),
                potential.y.ravel(),
                potential.values.ravel(),
                strict=True,
            ):
                writer.writerow([x, y, value])

        return output_path

    def export_field_to_csv(
        self,
        field: ElectricField,
        path: str | Path,
        include_magnitude: bool = True,
    ) -> Path:
        """
        Export electric field grid to CSV.

        Columns
        -------
        x, y, ex, ey, magnitude
        """

        if not isinstance(field, ElectricField):
            raise TypeError("field must be an instance of ElectricField.")

        output_path = _prepare_output_path(path)
        magnitude = field.magnitude if include_magnitude else None

        with output_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter=self.delimiter)

            if include_magnitude:
                writer.writerow(["x", "y", "ex", "ey", "magnitude"])

                for x, y, ex, ey, mag in zip(
                    field.x.ravel(),
                    field.y.ravel(),
                    field.ex.ravel(),
                    field.ey.ravel(),
                    magnitude.ravel(),
                    strict=True,
                ):
                    writer.writerow([x, y, ex, ey, mag])
            else:
                writer.writerow(["x", "y", "ex", "ey"])

                for x, y, ex, ey in zip(
                    field.x.ravel(),
                    field.y.ravel(),
                    field.ex.ravel(),
                    field.ey.ravel(),
                    strict=True,
                ):
                    writer.writerow([x, y, ex, ey])

        return output_path

    def export_trajectory_to_csv(
        self,
        result: IntegrationResult,
        path: str | Path,
    ) -> Path:
        """
        Export test particle trajectory to CSV.

        Columns
        -------
        t, x, y, vx, vy
        """

        if not isinstance(result, IntegrationResult):
            raise TypeError("result must be an instance of IntegrationResult.")

        output_path = _prepare_output_path(path)

        with output_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter=self.delimiter)
            writer.writerow(["t", "x", "y", "vx", "vy"])

            for t, x, y, vx, vy in zip(
                result.time,
                result.x,
                result.y,
                result.vx,
                result.vy,
                strict=True,
            ):
                writer.writerow([t, x, y, vx, vy])

        return output_path

    def export_static_solution_to_npz(
        self,
        solution: StaticFieldSolution,
        path: str | Path,
    ) -> Path:
        """
        Export full static field solution to compressed NumPy file.

        The file may contain:
        - x
        - y
        - potential
        - ex
        - ey
        """

        if not isinstance(solution, StaticFieldSolution):
            raise TypeError("solution must be an instance of StaticFieldSolution.")

        output_path = _prepare_output_path(path)

        data: dict[str, np.ndarray] = {
            "x": solution.grid.x,
            "y": solution.grid.y,
        }

        if solution.potential is not None:
            data["potential"] = solution.potential.values

        if solution.electric_field is not None:
            data["ex"] = solution.electric_field.ex
            data["ey"] = solution.electric_field.ey

        np.savez_compressed(output_path, **data)

        return output_path


def _prepare_output_path(path: str | Path) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    return output_path
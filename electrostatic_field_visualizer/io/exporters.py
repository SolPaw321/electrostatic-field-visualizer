"""
Low-level export helpers.

This module contains generic file writing utilities used by higher-level
services. It intentionally avoids GUI and plotting dependencies.
"""

from __future__ import annotations

import csv
import json
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any


def write_json(
    data: Mapping[str, Any],
    path: str | Path,
    indent: int = 2,
    ensure_ascii: bool = False,
    overwrite: bool = True,
) -> Path:
    """
    Write mapping to JSON file.
    """

    if not isinstance(data, Mapping):
        raise TypeError("data must be a mapping.")

    output_path = _prepare_output_path(path)

    if output_path.exists() and not overwrite:
        raise FileExistsError(f"File already exists: {output_path}")

    text = json.dumps(
        data,
        indent=indent,
        ensure_ascii=ensure_ascii,
    )

    output_path.write_text(text, encoding="utf-8")

    return output_path


def read_json(path: str | Path) -> Any:
    """
    Read JSON file.
    """

    input_path = Path(path)

    if not input_path.exists():
        raise FileNotFoundError(f"File does not exist: {input_path}")

    return json.loads(input_path.read_text(encoding="utf-8"))


def write_csv_rows(
    path: str | Path,
    headers: Sequence[str],
    rows: Iterable[Sequence[Any]],
    delimiter: str = ",",
    overwrite: bool = True,
) -> Path:
    """
    Write rows to a CSV file.
    """

    output_path = _prepare_output_path(path)

    if output_path.exists() and not overwrite:
        raise FileExistsError(f"File already exists: {output_path}")

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter=delimiter)
        writer.writerow(headers)

        for row in rows:
            writer.writerow(row)

    return output_path


def read_csv_rows(
    path: str | Path,
    delimiter: str = ",",
) -> list[dict[str, str]]:
    """
    Read CSV file as a list of dictionaries.
    """

    input_path = Path(path)

    if not input_path.exists():
        raise FileNotFoundError(f"File does not exist: {input_path}")

    with input_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, delimiter=delimiter)
        return list(reader)


def ensure_suffix(path: str | Path, suffix: str) -> Path:
    """
    Return path with selected suffix.

    Example
    -------
    ensure_suffix("project", ".json") -> Path("project.json")
    """

    if not suffix.startswith("."):
        raise ValueError("suffix must start with a dot.")

    selected_path = Path(path)

    if selected_path.suffix == "":
        return selected_path.with_suffix(suffix)

    return selected_path


def _prepare_output_path(path: str | Path) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    return output_path
"""
Export dialog helpers.
"""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog


def ask_save_figure_path(parent: tk.Misc) -> Path | None:
    """
    Ask user for figure export path.
    """

    filename = filedialog.asksaveasfilename(
        parent=parent,
        title="Zapisz wykres",
        defaultextension=".png",
        filetypes=[
            ("PNG image", "*.png"),
            ("PDF document", "*.pdf"),
            ("SVG image", "*.svg"),
            ("All files", "*.*"),
        ],
    )

    if not filename:
        return None

    return Path(filename)
"""
Error dialog helpers.
"""

from __future__ import annotations

import traceback
import tkinter as tk
from tkinter import messagebox


def show_error(
    parent: tk.Misc,
    title: str,
    message: str,
    exception: Exception | None = None,
) -> None:
    """
    Show error dialog.

    If exception is provided, a short technical detail is appended.
    """

    full_message = message

    if exception is not None:
        full_message += f"\n\nSzczegóły:\n{type(exception).__name__}: {exception}"

    messagebox.showerror(
        title=title,
        message=full_message,
        parent=parent,
    )


def show_exception_details(
    parent: tk.Misc,
    exception: Exception,
    title: str = "Błąd programu",
) -> None:
    """
    Show full exception traceback in a separate dialog window.
    """

    window = tk.Toplevel(parent)
    window.title(title)
    window.geometry("900x500")

    frame = tk.Frame(window)
    frame.pack(fill="both", expand=True)

    text = tk.Text(frame, wrap="none")
    text.grid(row=0, column=0, sticky="nsew")

    scrollbar_y = tk.Scrollbar(frame, orient="vertical", command=text.yview)
    scrollbar_y.grid(row=0, column=1, sticky="ns")

    scrollbar_x = tk.Scrollbar(frame, orient="horizontal", command=text.xview)
    scrollbar_x.grid(row=1, column=0, sticky="ew")

    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    text.configure(
        yscrollcommand=scrollbar_y.set,
        xscrollcommand=scrollbar_x.set,
    )

    details = "".join(
        traceback.format_exception(
            type(exception),
            exception,
            exception.__traceback__,
        )
    )

    text.insert("1.0", details)
    text.configure(state="disabled")
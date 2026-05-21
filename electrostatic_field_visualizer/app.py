"""
Application bootstrap for the Electrostatic Field Visualizer.

This module is responsible for:
- configuring logging,
- creating the main GUI window,
- starting the Tkinter event loop.

It should not contain physics, numerical computations or plotting logic.
"""

from __future__ import annotations

import logging
import sys
from dataclasses import dataclass
from pathlib import Path
from tkinter import TclError

from electrostatic_field_visualizer.config.settings import (
    AppSettings,
    DEFAULT_APP_SETTINGS,
)
from electrostatic_field_visualizer.utils.logging_config import (
    LoggingSettings,
    configure_logging,
    get_logger,
)


@dataclass(slots=True)
class ElectrostaticFieldApp:
    """
    Main application object.

    Parameters
    ----------
    settings:
        Global application settings.

    log_level:
        Logging level used by the application.

    log_file:
        Optional path to a log file.
    """

    settings: AppSettings = DEFAULT_APP_SETTINGS
    log_level: int = logging.INFO
    log_file: str | Path | None = None

    def run(self) -> int:
        """
        Start the application.

        Returns
        -------
        int
            Process exit code.
        """

        logger = self._configure_logging()

        try:
            logger.info("Starting Electrostatic Field Visualizer.")

            window = self._create_main_window()
            window.mainloop()

            logger.info("Application closed successfully.")
            return 0

        except KeyboardInterrupt:
            logger.info("Application interrupted by user.")
            return 130

        except TclError as error:
            logger.exception("Tkinter failed to start.")
            self._print_startup_error(
                "Nie udało się uruchomić interfejsu graficznego Tkinter.",
                error,
            )
            return 1

        except Exception as error:
            logger.exception("Unhandled application error.")
            self._print_startup_error(
                "Wystąpił nieobsłużony błąd aplikacji.",
                error,
            )
            return 1

    def _configure_logging(self) -> logging.Logger:
        """
        Configure project logger.
        """

        return configure_logging(
            LoggingSettings(
                level=self.log_level,
                log_file=self.log_file,
                log_to_console=True,
            )
        )

    def _create_main_window(self):
        """
        Create main GUI window.

        The import is intentionally local. This keeps importing ``app.py`` cheap
        and delays Tkinter/Matplotlib GUI imports until the application starts.
        """

        from electrostatic_field_visualizer.gui.main_window import MainWindow

        return MainWindow(settings=self.settings)

    @staticmethod
    def _print_startup_error(message: str, error: Exception) -> None:
        """
        Print startup error to stderr.

        GUI may not be available here, so we do not use a messagebox.
        """

        print(message, file=sys.stderr)
        print(f"{type(error).__name__}: {error}", file=sys.stderr)


def run_app(
    settings: AppSettings = DEFAULT_APP_SETTINGS,
    log_level: int = logging.INFO,
    log_file: str | Path | None = None,
) -> int:
    """
    Convenience function for starting the application.
    """

    app = ElectrostaticFieldApp(
        settings=settings,
        log_level=log_level,
        log_file=log_file,
    )

    return app.run()
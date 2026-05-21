"""
Logging configuration utilities.

The project should use logging instead of print statements in application,
services and GUI layers.
"""

from __future__ import annotations

import logging
import sys
from dataclasses import dataclass
from pathlib import Path


DEFAULT_LOGGER_NAME = "electrostatic_field_visualizer"
DEFAULT_LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
DEFAULT_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


@dataclass(frozen=True, slots=True)
class LoggingSettings:
    """
    Logging configuration.
    """

    logger_name: str = DEFAULT_LOGGER_NAME
    level: int = logging.INFO
    log_to_console: bool = True
    log_file: str | Path | None = None
    file_mode: str = "a"
    fmt: str = DEFAULT_LOG_FORMAT
    datefmt: str = DEFAULT_DATE_FORMAT


def configure_logging(settings: LoggingSettings | None = None) -> logging.Logger:
    """
    Configure project logger and return it.

    Existing handlers are removed to avoid duplicated log messages when the
    function is called more than once.
    """

    selected_settings = settings or LoggingSettings()

    logger = logging.getLogger(selected_settings.logger_name)
    logger.setLevel(selected_settings.level)
    logger.propagate = False

    logger.handlers.clear()

    formatter = logging.Formatter(
        fmt=selected_settings.fmt,
        datefmt=selected_settings.datefmt,
    )

    if selected_settings.log_to_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(selected_settings.level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    if selected_settings.log_file is not None:
        log_path = Path(selected_settings.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(
            filename=log_path,
            mode=selected_settings.file_mode,
            encoding="utf-8",
        )
        file_handler.setLevel(selected_settings.level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    """
    Return child logger for the project.

    Examples
    --------
    get_logger(__name__)
    """

    if name is None:
        return logging.getLogger(DEFAULT_LOGGER_NAME)

    if name == DEFAULT_LOGGER_NAME:
        return logging.getLogger(DEFAULT_LOGGER_NAME)

    return logging.getLogger(f"{DEFAULT_LOGGER_NAME}.{name}")


def set_log_level(level: int | str, logger_name: str = DEFAULT_LOGGER_NAME) -> None:
    """
    Change log level for project logger and its handlers.
    """

    selected_level = _resolve_log_level(level)
    logger = logging.getLogger(logger_name)
    logger.setLevel(selected_level)

    for handler in logger.handlers:
        handler.setLevel(selected_level)


def _resolve_log_level(level: int | str) -> int:
    if isinstance(level, int):
        return level

    if isinstance(level, str):
        normalized = level.strip().upper()

        if normalized in logging._nameToLevel:
            return logging._nameToLevel[normalized]

    raise ValueError(f"Unsupported log level: {level!r}.")
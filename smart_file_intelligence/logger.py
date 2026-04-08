"""
Logging setup for Smart File Intelligence System.

Logs go to console (INFO+) and to logs/app.log (all configured levels).
"""

import logging
import sys

from smart_file_intelligence.config import LOG_DIR, LOG_FILE

# Single logger name used across the app
LOGGER_NAME = "smart_file_intel"


def setup_logging(level: int = logging.DEBUG) -> logging.Logger:
    """
    Configure the application logger with file + console handlers.
    Creates logs/ if missing.
    """
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(level)

    # Avoid duplicate handlers if setup_logging is called twice
    if logger.handlers:
        return logger

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(fmt)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def get_logger() -> logging.Logger:
    """Return the application logger (call setup_logging first in entrypoints)."""
    return logging.getLogger(LOGGER_NAME)


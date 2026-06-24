"""Logging setup via loguru."""

import sys

from loguru import logger

__all__ = ["configure_logging", "get_logger"]


def configure_logging(level: str = "INFO") -> None:
    logger.remove()
    logger.add(
        sys.stderr,
        level=level.upper(),
        format="{time:HH:mm:ss} [{level}] {name} - {message}",
        colorize=True,
    )


def get_logger(name: str = "batiscan") -> logger:
    return logger.bind(name=name)

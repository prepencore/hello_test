"""File loading helpers with friendly error messages."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class LoaderError(Exception):
    """Raised when a file cannot be loaded or parsed."""


def load_config(path: str | Path) -> str:
    """Load a device configuration from a plain text file.

    Args:
        path: Path to the config file.

    Returns:
        The file contents as a string.

    Raises:
        LoaderError: If the file is missing or unreadable.
    """
    p = Path(path)
    if not p.exists():
        raise LoaderError(f"Config file not found: {p}")
    if not p.is_file():
        raise LoaderError(f"Config path is not a file: {p}")
    try:
        return p.read_text(encoding="utf-8")
    except OSError as exc:
        raise LoaderError(f"Could not read config {p}: {exc}") from exc


def load_rules(path: str | Path) -> dict[str, Any]:
    """Load a YAML rules file.

    Args:
        path: Path to the YAML file.

    Returns:
        Parsed YAML document as a dictionary.

    Raises:
        LoaderError: If the file is missing, unreadable, or invalid YAML.
    """
    p = Path(path)
    if not p.exists():
        raise LoaderError(f"Rules file not found: {p}")
    if not p.is_file():
        raise LoaderError(f"Rules path is not a file: {p}")
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        raise LoaderError(f"Could not read rules {p}: {exc}") from exc
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise LoaderError(f"Invalid YAML in {p}: {exc}") from exc
    if not isinstance(data, dict):
        raise LoaderError(
            f"Rules file {p} must contain a YAML mapping at the top level."
        )
    return data

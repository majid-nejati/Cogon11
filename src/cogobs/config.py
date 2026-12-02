"""Configuration loading helpers for cogobs."""

from pathlib import Path
from typing import Any

import yaml


def load_config(path: str | Path) -> dict[str, Any]:
    """Load a YAML configuration file as a dictionary."""
    with Path(path).open(encoding="utf-8") as stream:
        data = yaml.safe_load(stream) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected a mapping in configuration file: {path}")
    return data


def load(path: str) -> dict:
    """Load a YAML configuration, applying an optional parent via ``extends``."""
    p = Path(path)
    cfg = yaml.safe_load(p.read_text(encoding="utf-8"))
    parent = cfg.pop("extends", None)
    if parent:
        base = yaml.safe_load((p.parent / parent).read_text(encoding="utf-8"))
        base.update(cfg)
        return base
    return cfg

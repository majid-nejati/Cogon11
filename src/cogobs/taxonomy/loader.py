"""Load vector taxonomy data."""

import json
from pathlib import Path
from typing import Any


def load_taxonomy(path: str | Path) -> dict[str, Any]:
    """Load a taxonomy JSON file and validate its top-level structure."""
    with Path(path).open(encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, dict):
        raise ValueError("Taxonomy must be a JSON object")
    return data

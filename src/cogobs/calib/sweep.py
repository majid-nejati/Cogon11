"""Calibration sweep helpers."""

from collections.abc import Iterable


def sweep(values: Iterable[float]) -> list[float]:
    """Return the supplied calibration values as a concrete list."""
    return list(values)

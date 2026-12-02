"""English text normalization."""

from .common import normalize_unicode


def normalize(text: str) -> str:
    """Apply basic Unicode normalization to English text."""
    return normalize_unicode(text)

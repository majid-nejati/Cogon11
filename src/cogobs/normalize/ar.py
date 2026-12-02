"""Arabic text normalization."""

from .common import normalize_unicode


def normalize(text: str) -> str:
    """Apply basic Unicode normalization to Arabic text."""
    return normalize_unicode(text)

"""Persian (Farsi) text normalization."""

from .common import normalize_unicode


def normalize(text: str) -> str:
    """Normalize Persian text and unify common Arabic character variants."""
    return normalize_unicode(text).replace("ي", "ی").replace("ك", "ک")

"""Shared normalization helpers."""

import unicodedata


def normalize_unicode(text: str) -> str:
    """Normalize text to Unicode NFC and trim surrounding whitespace."""
    return unicodedata.normalize("NFC", text).strip()

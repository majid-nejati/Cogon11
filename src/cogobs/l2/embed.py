"""انتزاع امبدینگ + پیاده‌سازی آفلاین لنگرمحور.

AnchorEmbedder متن را به فضای ۷۶ زیربردار نگاشت می‌کند:
برای هر لنگر، بیشترین شباهت واژگانی با نمونهٔ هر سه زبان.
چون نمونه‌ها موازی‌اند، بردارها بین‌زبانی هم‌تراز می‌شوند.
"""
from __future__ import annotations

import math
import re
from typing import Protocol

from cogobs import normalize
from cogobs.taxonomy.loader import Taxonomy

_TRIGRAM = re.compile(r".{1,3}")


def _grams(s: str) -> set[str]:
    return set(_TRIGRAM.findall(s.replace(" ", "_")))


def _jacc(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


class Embedder(Protocol):
    dim: int
    def embed(self, lang: str, text: str) -> list[float]: ...


class AnchorEmbedder:
    """آفلاین، قطعی، بدون مدل. برای آزمون خط لوله، نه برای دقت نهایی."""

    def __init__(self, tax: Taxonomy):
        self.ids = sorted(tax._v)
        self.dim = len(self.ids)
        self._anchors = [
            [_grams(normalize.search(l, tax.get(v).exemplars[l]))
             for l in ("fa", "ar", "en")]
            for v in self.ids
        ]

    def embed(self, lang: str, text: str) -> list[float]:
        g = _grams(normalize.search(lang, text))
        return [max(_jacc(g, a) for a in per_lang) for per_lang in self._anchors]


class HttpEmbedder:
    """برای مدل چندزبانهٔ واقعی (multilingual-e5 / BGE-M3) روی سرور محلی."""

    def __init__(self, url: str, dim: int = 1024):
        self.url, self.dim = url, dim

    def embed(self, lang: str, text: str) -> list[float]:
        import json, urllib.request
        req = urllib.request.Request(
            self.url, data=json.dumps({"lang": lang, "text": text}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            v = json.loads(r.read())["vector"]
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / n for x in v]


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)

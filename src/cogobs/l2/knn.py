"""مرحلهٔ ۲ آبشار: kNN روی پیکرهٔ بذر. نسخه: 1"""
from dataclasses import dataclass

from .embed import Embedder, cosine

KNN_ACCEPT = 0.72


@dataclass(frozen=True)
class Neighbor:
    vector: str
    sim: float


class KNN:
    def __init__(self, embedder: Embedder, seeds: list[tuple[str, str, str]]):
        """seeds: [(lang, text_search_normalized, vector_id)]"""
        self.embedder = embedder
        self._x = [(lang, embedder.embed(lang, t), v) for lang, t, v in seeds]

    def top(self, lang: str, text: str, k: int = 5) -> list[Neighbor]:
        q = self.embedder.embed(lang, text)
        scored = sorted(((cosine(q, x), v) for _, x, v in self._x), reverse=True)
        return [Neighbor(v, round(s, 4)) for s, v in scored[:k]]

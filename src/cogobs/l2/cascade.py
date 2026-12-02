"""دروازهٔ کرپندورف به‌ازای (خانواده × زبان). نسخه: 1"""
from dataclasses import dataclass

ALPHA_MIN = 0.67


@dataclass(frozen=True)
class Gate:
    family: str
    lang: str
    alpha: float

    @property
    def state(self) -> str:
        if self.alpha >= ALPHA_MIN:
            return "open"
        return "closed"


class GateBoard:
    def __init__(self, gates: list[Gate]):
        self._g = {(g.family, g.lang): g for g in gates}

    def state(self, family: str, lang: str) -> str:
        g = self._g.get((family, lang))
        return g.state if g else "unverified"

    def allows(self, family: str, lang: str) -> bool:
        return self.state(family, lang) != "closed"

    def report(self) -> list[dict]:
        return [{"family": g.family, "lang": g.lang,
                 "alpha": g.alpha, "state": g.state} for g in self._g.values()]

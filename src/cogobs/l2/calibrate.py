"""کالیبراسیون ایزوتونیک (PAVA). بدون sklearn. نسخه: 1"""
from __future__ import annotations


class Isotonic:
    def __init__(self, xs: list[float], ys: list[float]):
        pairs = sorted(zip(xs, ys))
        self.pts = _pava([(x, float(y), 1) for x, y in pairs])

    def predict(self, x: float) -> float:
        pts = self.pts
        if not pts:
            return x
        if x <= pts[0][0]:
            return pts[0][1]
        if x >= pts[-1][0]:
            return pts[-1][1]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= x <= x1:
                if x1 == x0:
                    return y1
                t = (x - x0) / (x1 - x0)
                return y0 + t * (y1 - y0)
        return pts[-1][1]


def _pava(blocks: list[tuple[float, float, int]]) -> list[tuple[float, float]]:
    merged = True
    while merged and len(blocks) > 1:
        merged = False
        out, i = [], 0
        while i < len(blocks):
            if i + 1 < len(blocks) and \
               blocks[i][1] / blocks[i][2] > blocks[i + 1][1] / blocks[i + 1][2]:
                a, b = blocks[i], blocks[i + 1]
                out.append((a[0], a[1] + b[1], a[2] + b[2]))
                i += 2
                merged = True
            else:
                out.append(blocks[i])
                i += 1
        blocks = out
    return [(x, s / n) for x, s, n in blocks]


class CalibratorRegistry:
    """کالیبراتور به‌ازای (خانواده × زبان). نبودِ کالیبراتور = خروجی خام."""

    def __init__(self):
        self._f: dict[tuple[str, str], Isotonic] = {}

    def fit(self, family: str, lang: str, xs, ys) -> None:
        self._f[(family, lang)] = Isotonic(list(xs), list(ys))

    def apply(self, family: str, lang: str, p: float) -> float:
        cal = self._f.get((family, lang))
        return round(cal.predict(p), 3) if cal else round(p, 3)

    def fitted(self) -> list[tuple[str, str]]:
        return sorted(self._f)

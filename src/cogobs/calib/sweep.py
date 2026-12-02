"""جاروب آستانه روی مجموعهٔ طلا. خروجی: سطح هزینه و نقطهٔ کمینه."""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from itertools import product

GRID = [round(0.10 + 0.05 * i, 2) for i in range(9)]  # 0.10 .. 0.50


@dataclass
class Row:
    item_id: str
    lang: str
    p: float
    is_positive: bool


@dataclass
class Cell:
    t_low: float
    t_high: float
    tp: int
    fp: int
    tn: int
    fn: int
    abstained: int
    precision: float | None
    coverage: float
    cost: float


def evaluate(rows: list[Row], t_low: float, t_high: float,
             c_fp: float, c_fn: float, c_queue: float) -> Cell:
    if t_low > t_high:
        raise ValueError("t_low نباید از t_high بیشتر باشد")
    tp = fp = tn = fn = abst = 0
    for r in rows:
        if r.p >= t_high:
            tp += r.is_positive
            fp += not r.is_positive
        elif r.p <= t_low:
            tn += not r.is_positive
            fn += r.is_positive
        else:
            abst += 1
    decided = tp + fp
    precision = tp / decided if decided else None
    cost = c_fp * fp + c_fn * fn + c_queue * abst
    return Cell(t_low, t_high, tp, fp, tn, fn, abst, precision,
                (tp + fp + tn + fn) / len(rows) if rows else 0.0, cost)


def sweep(rows: list[Row], c_fp: float, c_fn: float, c_queue: float,
          grid: list[float] = GRID) -> dict:
    cells = [evaluate(rows, lo, hi, c_fp, c_fn, c_queue)
             for lo, hi in product(grid, grid) if lo <= hi]
    best = min(cells, key=lambda c: c.cost)
    return {
        "n": len(rows),
        "cost_params": {"c_fp": c_fp, "c_fn": c_fn, "c_queue": c_queue},
        "best": asdict(best),
        "cells": [asdict(c) for c in cells],
    }


def sweep_by_lang(rows: list[Row], **kw) -> dict:
    out = {}
    for lang in sorted({r.lang for r in rows}):
        out[lang] = sweep([r for r in rows if r.lang == lang], **kw)
    out["_pooled"] = sweep(rows, **kw)
    return out


def load_csv(path: str) -> list[Row]:
    import csv
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for d in csv.DictReader(f):
            rows.append(Row(d["item_id"], d["lang"],
                            float(d["p"]), d["is_positive"] == "1"))
    return rows


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--c-fp", type=float, default=1.0)
    ap.add_argument("--c-fn", type=float, default=6.0)
    ap.add_argument("--c-queue", type=float, default=0.4)
    a = ap.parse_args()
    res = sweep_by_lang(load_csv(a.gold),
                        c_fp=a.c_fp, c_fn=a.c_fn, c_queue=a.c_queue)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    b = res["_pooled"]["best"]
    print(f"کمینه: t_low={b['t_low']} t_high={b['t_high']} "
          f"هزینه={b['cost']:.1f} دقت={b['precision']}")
"""آزمون اتصال بین‌زبانی: آیا نزدیک‌ترین همسایهٔ هر سند، هم‌سه‌گانهٔ آن است؟"""
from __future__ import annotations

import json

from cogobs.l2.embed import Embedder, cosine

LINK_THRESHOLD = 0.50


def evaluate(embedder: Embedder, docs: list[dict],
             triplets: list[dict]) -> dict:
    mate = {}
    for t in triplets:
        for d in t["docs"]:
            mate[d] = set(t["docs"]) - {d}

    vecs = {d["id"]: embedder.embed(d["lang"], d["body"]) for d in docs}
    ids = [d["id"] for d in docs]
    pos_ids = set(mate)
    hits, neg_fp, neg_n = 0, 0, 0
    per_item = []

    for i in ids:
        ranked = sorted(((cosine(vecs[i], vecs[j]), j) for j in ids if j != i),
                        reverse=True)
        top_sim, top_id = ranked[0]
        if i in pos_ids:
            ok = top_id in mate[i]
            hits += ok
            per_item.append({"id": i, "top": top_id,
                             "sim": round(top_sim, 4), "hit": ok})
        else:
            neg_n += 1
            neg_fp += top_sim >= LINK_THRESHOLD
            per_item.append({"id": i, "top": top_id,
                             "sim": round(top_sim, 4), "negative": True})

    n_pos = len(pos_ids)
    return {
        "embedder": type(embedder).__name__,
        "n_positive": n_pos, "n_negative": neg_n,
        "recall_at_1": round(hits / n_pos, 3) if n_pos else 0.0,
        "negative_fp": neg_fp,
        "threshold": LINK_THRESHOLD,
        "per_item": per_item,
    }


def load_docs(path: str) -> list[dict]:
    return [json.loads(l) for l in open(path, encoding="utf-8")]

import json, sys
from cogobs import normalize
from cogobs.config import load as load_cfg
from cogobs.l2.cascade import Cascade
from cogobs.l2.calibrate import CalibratorRegistry
from cogobs.l2.embed import AnchorEmbedder
from cogobs.l2.gates import Gate, GateBoard
from cogobs.l2.knn import KNN
from cogobs.l2.llm import MockLLM
from cogobs.taxonomy.loader import load as load_tax

cfg = load_cfg("config/dev.yaml")
tax = load_tax()
emb = AnchorEmbedder(tax)

seeds = [(d["lang"], d["text"], d["vector"])
         for d in map(json.loads, open("data/seed_corpus.jsonl", encoding="utf-8"))]

gates = GateBoard([Gate(f, l, 0.80) for f in ("V1", "V4", "V5")
                   for l in ("fa", "ar", "en")])

cas = Cascade(KNN(emb, seeds), MockLLM(emb), CalibratorRegistry(),
              gates, floor=cfg["abstain"]["floor"])

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
out = open("reports/cascade.jsonl", "w", encoding="utf-8")
n_abst = 0
for r in rows:
    rec = cas.as_record(r["id"], r["lang"], r["body"])
    n_abst += rec["abstained"]
    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
out.close()
print(f"{len(rows)} سند | امتناع: {n_abst} ({n_abst/len(rows):.0%})")

import json
import pytest
from cogobs.l2.cascade import Cascade
from cogobs.l2.calibrate import CalibratorRegistry
from cogobs.l2.embed import AnchorEmbedder
from cogobs.l2.gates import Gate, GateBoard
from cogobs.l2.knn import KNN
from cogobs.l2.llm import MockLLM
from cogobs.taxonomy.loader import load as load_tax

@pytest.fixture(scope="module")
def cas():
    tax = load_tax()
    emb = AnchorEmbedder(tax)
    seeds = [(d["lang"], d["text"], d["vector"])
             for d in map(json.loads, open("data/seed_corpus.jsonl"))]
    gates = GateBoard([Gate(f, l, 0.85) for f in ("V1","V4","V5")
                       for l in ("fa","ar","en")])
    return Cascade(KNN(emb, seeds), MockLLM(emb), CalibratorRegistry(),
                   gates, floor=0.30)

def test_clear_victimhood_coded_by_rules(cas):
    rec = cas.as_record("t1", "fa", "ما همیشه قربانی بودیم. این ظلم است.")
    assert "V5.1" in rec["accepted"]
    assert {c["method"] for c in rec["codings"]} >= {"rule"}

def test_neutral_mostly_abstains(cas):
    rec = cas.as_record("t2", "en", "The board met at 10.")
    assert rec["abstained"] or not rec["accepted"]

def test_closed_gate_drops_family(cas):
    cas.gates = GateBoard([Gate("V5", "fa", 0.50),
                           Gate("V1", "fa", 0.85), Gate("V4", "fa", 0.85)])
    rec = cas.as_record("t3", "fa", "ما قربانی بودیم، ظلم است.")
    assert all(c["family"] != "V5" for c in rec["codings"])

def test_floor_controls_abstention():
    tax = load_tax(); emb = AnchorEmbedder(tax)
    seeds = [(d["lang"], d["text"], d["vector"])
             for d in map(json.loads, open("data/seed_corpus.jsonl"))]
    g = GateBoard([Gate("V5", "fa", 0.85)])
    lo = Cascade(KNN(emb, seeds), MockLLM(emb), CalibratorRegistry(), g, 0.10)
    hi = Cascade(KNN(emb, seeds), MockLLM(emb), CalibratorRegistry(), g, 0.95)
    txt = "ما قربانی بودیم"
    assert len(lo.as_record("a", "fa", txt)["accepted"]) > \
           len(hi.as_record("b", "fa", txt)["accepted"])

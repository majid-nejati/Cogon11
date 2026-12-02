import pytest
from cogobs import normalize
from cogobs.l2 import rules
from cogobs.l2.calibrate import Isotonic
from cogobs.l2.gates import Gate, GateBoard

def test_rule_hits_v5_victimhood():
    hits = rules.apply(normalize.search("fa", "ما همیشه قربانی بودیم"))
    assert "V5.1" in {h.vector for h in hits}

def test_rule_hits_v1_frequency():
    hits = rules.apply(normalize.search("fa", "هر ۵ دقیقه یک اعلان"))
    assert "V1.1" in {h.vector for h in hits}

def test_no_false_hit_on_neutral():
    hits = rules.apply(normalize.search("en", "The board met at 10."))
    assert len(hits) <= 1

def test_isotonic_is_monotone():
    iso = Isotonic([0.1, 0.2, 0.3, 0.4], [0.6, 0.4, 0.7, 0.5])
    ys = [iso.predict(x) for x in (0.1, 0.2, 0.3, 0.4)]
    assert ys == sorted(ys)

def test_gate_closed_blocks():
    gb = GateBoard([Gate("V5", "ar", 0.55)])
    assert gb.allows("V5", "ar") is False
    assert gb.allows("V5", "fa") is True          # unverified

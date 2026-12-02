import pytest
from cogobs.l2.embed import AnchorEmbedder
from cogobs.taxonomy.loader import load as load_tax
from cogobs.xling.link import evaluate, load_docs
import json

@pytest.fixture(scope="module")
def res():
    tax = load_tax()
    return evaluate(AnchorEmbedder(tax),
                    load_docs("data/documents.jsonl"),
                    json.load(open("data/triplets.json")))

def test_recall_meets_acceptance(res):
    assert res["recall_at_1"] >= 0.85, res

def test_negatives_do_not_cross_link(res):
    assert res["negative_fp"] <= 1, res

# tests/test_taxonomy.py
import pytest
from cogobs.taxonomy.loader import load

def test_has_76_subvectors():
    assert len(load()) == 76

def test_has_14_families():
    assert len(load().families()) == 14

def test_every_vector_has_three_langs():
    for vid in load()._v:
        assert set(load().get(vid).exemplars) == {"fa", "ar", "en"}

def test_missing_id_raises():
    with pytest.raises(KeyError):
        load().get("V99.1")
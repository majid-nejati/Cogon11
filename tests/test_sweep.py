# tests/test_sweep.py
from cogobs.calib.sweep import Row, evaluate, sweep

ROWS = ([Row(f"p{i}", "fa", 0.85, True) for i in range(10)] +
        [Row(f"n{i}", "fa", 0.15, False) for i in range(10)])

def test_perfect_separation_is_free():
    c = evaluate(ROWS, 0.30, 0.70, 1.0, 6.0, 0.4)
    assert c.cost == 0 and c.precision == 1.0 and c.abstained == 0

def test_wide_band_costs_queue():
    c = evaluate(ROWS, 0.10, 0.90, 1.0, 6.0, 0.4)
    assert c.abstained == 20 and c.cost == 8.0

def test_fn_weighs_more_than_fp():
    rows = [Row("a", "fa", 0.5, True)]
    assert evaluate(rows, 0.10, 0.90, 1.0, 6.0, 0.0).cost == 6.0

def test_sweep_picks_perfect_cell():
    best = sweep(ROWS, 1.0, 6.0, 0.4)["best"]
    assert best["cost"] == 0
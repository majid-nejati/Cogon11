from cogobs.calib.sweep import sweep


def test_sweep_materializes_values():
    assert sweep((value for value in [0.1, 0.5])) == [0.1, 0.5]

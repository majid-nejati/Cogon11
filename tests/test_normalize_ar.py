from cogobs.normalize.ar import normalize


def test_normalize_ar_trims_whitespace():
    assert normalize("  مرحبا  ") == "مرحبا"

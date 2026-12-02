from cogobs.normalize.en import normalize


def test_normalize_en_trims_whitespace():
    assert normalize("  hello  ") == "hello"

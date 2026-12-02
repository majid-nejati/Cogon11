from cogobs.normalize.fa import normalize


def test_normalize_fa_unifies_common_letters():
    assert normalize("كيك") == "کیک"

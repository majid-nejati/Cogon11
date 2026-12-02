from cogobs.normalize.ar import normalize


def test_normalize_ar_trims_whitespace():
    assert normalize("  مرحبا  ") == "مرحبا"


def test_harakat_removed():
    assert search("ar", "مُحَمَّدٌ") == "محمد"

def test_alef_folded():
    assert search("ar", "أحمد") == "احمد"

def test_taa_marbuta_folded_in_search_only():
    assert search("ar", "مدينة") == "مدينه"
    assert display("ar", "مدينة") == "مدينة"

def test_indic_digits_folded():
    assert search("ar", "٤١") == "41"
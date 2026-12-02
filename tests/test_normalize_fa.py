# tests/test_normalize_fa.py
from cogobs.normalize import search, display


def test_normalize_fa_unifies_common_letters():
    assert normalize("كيك") == "کیک"


def test_arabic_letters_folded():
    assert search("fa", "كتاب") == "کتاب"

def test_yeh_folded():
    assert search("fa", "ي") == "ی"

def test_harakat_removed():
    assert search("fa", "كِتَاب") == "کتاب"

def test_alef_variants_folded_in_search_only():
    assert search("fa", "أزادي") == "ازادی"
    assert display("fa", "أزادي") == "ازادی"

def test_zwnj_to_space_in_search():
    assert search("fa", "کتاب‌ها") == "کتاب ها"

def test_digits_folded():
    assert search("fa", "۱۴۰۲") == "1402"

def test_whitespace_collapsed():
    assert search("fa", "  یک   دو  ") == "یک دو"
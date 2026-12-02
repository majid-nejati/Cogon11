from cogobs.normalize.en import normalize
from cogobs.normalize import search


def test_normalize_en_trims_whitespace():
    assert normalize("  hello  ") == "hello"

def test_lowercased():
    assert search("en", "Hello World") == "hello world"

def test_smart_quotes_folded():
    assert search("en", "“x”") == '"x"'

def test_em_dash_folded():
    assert search("en", "a—b") == "a-b"
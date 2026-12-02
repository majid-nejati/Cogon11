import json

from cogobs.taxonomy.loader import load_taxonomy


def test_load_taxonomy(tmp_path):
    path = tmp_path / "taxonomy.json"
    path.write_text(json.dumps({"version": 1, "vectors": []}), encoding="utf-8")
    assert load_taxonomy(path)["version"] == 1

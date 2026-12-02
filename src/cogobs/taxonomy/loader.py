"""Load vector taxonomy data."""
import json
from dataclasses import dataclass
from pathlib import Path

TAXONOMY_PATH = Path(__file__).parents[3] / "data" / "vector_taxonomy.json"


@dataclass(frozen=True)
class Vector:
    id: str
    family: str
    definition: str
    exemplars: dict[str, str]
    dims: dict[str, int]


class Taxonomy:
    def __init__(self, raw: dict):
        self._v: dict[str, Vector] = {}
        for fam, node in raw.items():
            for vid, sub in node["sub"].items():
                if not vid.startswith(fam + "."):
                    raise ValueError(f"شناسهٔ ناسازگار: {vid} زیر {fam}")
                self._v[vid] = Vector(
                    id=vid, family=fam, definition=sub["def"],
                    exemplars={l: sub[l] for l in ("fa", "ar", "en")},
                    dims=node["dims"])

    def __len__(self):
        return len(self._v)

    def get(self, vid: str) -> Vector:
        return self._v[vid]

    def families(self) -> list[str]:
        return sorted({v.family for v in self._v.values()})

    def in_family(self, fam: str) -> list[Vector]:
        return [v for v in self._v.values() if v.family == fam]


def load(path: Path = TAXONOMY_PATH) -> Taxonomy:
    return Taxonomy(json.loads(path.read_text(encoding="utf-8")))
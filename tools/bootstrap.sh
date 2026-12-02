#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

mkdir -p config data/frames migrations src/cogobs/normalize \
         src/cogobs/taxonomy src/cogobs/l2 src/cogobs/calib \
         src/cogobs/eval src/cogobs/xling tools tests \
         .github/workflows

# ---------- metadata ----------
cat > .gitignore <<'EOF'
__pycache__/
*.egg-info/
.venv/
reports/
.cache/
.env
data/seed_natural_train.jsonl
data/seed_natural_test.jsonl
data/seed_corpus.jsonl
data/gold_sim.csv
data/gates.json
data/coding_sheet.csv
EOF

cat > LICENSE <<'EOF'
MIT License

Copyright (c) 2026 Majid Nejati

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
EOF

cat > pyproject.toml <<'EOF'
[project]
name = "cogobs"
version = "0.1.0"
description = "CPS-G cognitive observatory - calibration-first"
requires-python = ">=3.11"
dependencies = ["pyyaml>=6.0", "click>=8.1", "psycopg[binary]>=3.1", "pandas>=2.2"]

[project.optional-dependencies]
dev = ["pytest>=8.0", "ruff>=0.4"]

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
EOF

cat > .github/workflows/ci.yml <<'EOF'
name: ci
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - run: pip install -e ".[dev]"
      - run: ruff check src tools
      - run: make frames
      - run: make natural_eval
      - run: make human_eval
      - run: make bootstrap
      - run: pytest -q
      - run: python tools/doctor.py || true
      - uses: actions/upload-artifact@v4
        with:
          name: reports
          path: reports/
EOF

cat > config/base.yaml <<'EOF'
version: 1
langs: [fa, ar, en]

abstain:
  floor: 0.30
  ceiling: 0.70
  triage_mode: normal
  triage_modes:
    calm:   {floor: 0.40, ceiling: 0.80, sla_hours: 48}
    normal: {floor: 0.30, ceiling: 0.70, sla_hours: 24}
    surge:  {floor: 0.18, ceiling: 0.60, sla_hours: 4}
  queue_alert_threshold: 200

cost: {c_fp: 1.0, c_fn: 6.0, c_queue: 0.4}

gates: {alpha_min: 0.67, u_p_given_v_min: 0.70}

backend:
  embedder: anchor
  llm: mock
  embed_url: "http://127.0.0.1:8100/embed"
  embed_dim: 1024
  llm_url: "http://127.0.0.1:8101/classify"
  llm_budget: 5000
EOF

cat > config/dev.yaml <<'EOF'
extends: base.yaml
database_url: "postgresql://cogobs:cogobs@localhost:5432/cogobs"
storage_root: "./.storage"
synthetic_only: true
EOF

cat > src/cogobs/__init__.py <<'EOF'
EOF

cat > src/cogobs/config.py <<'EOF'
from pathlib import Path
import yaml

def load(path: str) -> dict:
    p = Path(path)
    cfg = yaml.safe_load(p.read_text(encoding="utf-8"))
    parent = cfg.pop("extends", None)
    if parent:
        base = yaml.safe_load((p.parent / parent).read_text(encoding="utf-8"))
        base.update(cfg)
        return base
    return cfg
EOF

cat > src/cogobs/normalize/common.py <<'EOF'
import re

NORMALIZER_VERSION = "1"

_BIDI = dict.fromkeys(
    map(ord, "\u200e\u200f\u202a\u202b\u202c\u202d\u202e"
             "\u2066\u2067\u2068\u2069\u00ad"), None)
_WS = re.compile(r"[ \t\r\n\u00a0]+")

def strip_bidi(s: str) -> str:
    return s.translate(_BIDI)

def collapse_ws(s: str) -> str:
    return _WS.sub(" ", s).strip()

class BaseNormalizer:
    lang = ""
    def display(self, s: str) -> str: raise NotImplementedError
    def search(self, s: str) -> str: raise NotImplementedError
EOF

cat > src/cogobs/normalize/fa.py <<'EOF'
import re
import unicodedata
from .common import BaseNormalizer, collapse_ws, strip_bidi

_AR2FA = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ۀ": "ه", "ة": "ه"})
_HARAKAT = re.compile(r"[\u064b-\u0652\u0670\u0640]")
_ALEF = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})
_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
_ZWNJ = "\u200c"

class PersianNormalizer(BaseNormalizer):
    lang = "fa"
    def display(self, s: str) -> str:
        s = unicodedata.normalize("NFC", s)
        s = strip_bidi(s)
        s = _HARAKAT.sub("", s)
        s = s.translate(_AR2FA)
        return collapse_ws(s)
    def search(self, s: str) -> str:
        s = self.display(s)
        s = s.translate(_ALEF).translate(_DIGITS).replace(_ZWNJ, " ")
        return collapse_ws(s)
EOF

cat > src/cogobs/normalize/ar.py <<'EOF'
import re
import unicodedata
from .common import BaseNormalizer, collapse_ws, strip_bidi

_HARAKAT = re.compile(r"[\u064b-\u0652\u0670\u0640\u06d6-\u06ed]")
_ALEF = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})
_SEARCH_ONLY = str.maketrans({"ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

class ArabicNormalizer(BaseNormalizer):
    lang = "ar"
    def display(self, s: str) -> str:
        s = unicodedata.normalize("NFC", s)
        s = strip_bidi(s)
        s = _HARAKAT.sub("", s)
        return collapse_ws(s)
    def search(self, s: str) -> str:
        s = self.display(s)
        s = s.translate(_ALEF).translate(_SEARCH_ONLY).translate(_DIGITS)
        return collapse_ws(s)
EOF

cat > src/cogobs/normalize/en.py <<'EOF'
import re
import unicodedata
from .common import BaseNormalizer, collapse_ws, strip_bidi

_QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'})
_DASHES = re.compile(r"[\u2010-\u2015\u2212]")

class EnglishNormalizer(BaseNormalizer):
    lang = "en"
    def display(self, s: str) -> str:
        s = unicodedata.normalize("NFKC", s)
        s = strip_bidi(s)
        s = s.translate(_QUOTES)
        s = _DASHES.sub("-", s)
        return collapse_ws(s)
    def search(self, s: str) -> str:
        return self.display(s).lower()
EOF

cat > src/cogobs/normalize/__init__.py <<'EOF'
from .common import NORMALIZER_VERSION
from .fa import PersianNormalizer
from .ar import ArabicNormalizer
from .en import EnglishNormalizer

_REGISTRY = {c.lang: c() for c in
             (PersianNormalizer, ArabicNormalizer, EnglishNormalizer)}

def get(lang: str):
    try:
        return _REGISTRY[lang]
    except KeyError:
        raise ValueError(f"زبان پشتیبانی نمی‌شود: {lang}") from None

def search(lang: str, s: str) -> str:
    return get(lang).search(s)

def display(lang: str, s: str) -> str:
    return get(lang).display(s)
EOF

cat > src/cogobs/taxonomy/__init__.py <<'EOF'
EOF

cat > src/cogobs/taxonomy/loader.py <<'EOF'
import json
from dataclasses import dataclass
from pathlib import Path

TAXONOMY_PATH = Path(__file__).parents[3] / "data" / "vector_taxonomy.json"

@dataclass(frozen=True)
class Vector:
    id: str
    family: str
    definition: str
    exemplars: dict
    dims: dict

class Taxonomy:
    def __init__(self, raw: dict):
        self._v = {}
        for fam, node in raw.items():
            for vid, sub in node["sub"].items():
                if not vid.startswith(fam + "."):
                    raise ValueError(f"شناسهٔ ناسازگار: {vid} زیر {fam}")
                self._v[vid] = Vector(vid, fam, sub["def"],
                                      {l: sub[l] for l in ("fa", "ar", "en")},
                                      node["dims"])
    def __len__(self): return len(self._v)
    def get(self, vid: str) -> Vector: return self._v[vid]
    def families(self): return sorted({v.family for v in self._v.values()})
    def in_family(self, fam: str):
        return [v for v in self._v.values() if v.family == fam]

def load(path: Path = TAXONOMY_PATH) -> Taxonomy:
    return Taxonomy(json.loads(path.read_text(encoding="utf-8")))
EOF

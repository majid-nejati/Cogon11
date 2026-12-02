"""هماهنگ‌کنندهٔ آبشار سه‌پله‌ای با حق امتناع. نسخه: 1"""
from __future__ import annotations

from dataclasses import dataclass, asdict

from cogobs import normalize

from . import rules
from .calibrate import CalibratorRegistry
from .gates import GateBoard
from .knn import KNN, KNN_ACCEPT
from .llm import LLMBackend

CASCADE_VERSION = "1"
RULE_MIN_HITS = 2          # حداقل تعداد برخورد در یک خانواده
RULE_MIN_WEIGHT = 0.7      # حداقل وزن برخورد سرگروه
LLM_CANDIDATES = 4


@dataclass
class Coding:
    vector: str
    family: str
    p_raw: float
    p_calibrated: float
    method: str
    abstained: bool
    gate: str


class Cascade:
    def __init__(self, knn: KNN, llm: LLMBackend,
                 calibrators: CalibratorRegistry, gates: GateBoard,
                 floor: float, families: tuple[str, ...] = ("V1", "V4", "V5")):
        self.knn, self.llm = knn, llm
        self.cal, self.gates = calibrators, gates
        self.floor, self.families = floor, families

    def code(self, lang: str, text: str) -> list[Coding]:
        s = normalize.search(lang, text)
        raw: list[tuple[str, float, str]] = []   # (vector, p, method)

        # پلهٔ ۱ — قواعد
        hits = rules.apply(s)
        for fam in self.families:
            fam_hits = [h for h in hits if h.vector.startswith(fam + ".")]
            if len(fam_hits) >= RULE_MIN_HITS and fam_hits[0].weight >= RULE_MIN_WEIGHT:
                raw.append((fam_hits[0].vector,
                            min(0.92, 0.5 + 0.14 * len(fam_hits)), "rule"))

        # پلهٔ ۲ — kNN
        if len(raw) < len(self.families):
            for n in self.knn.top(lang, s, k=3):
                if n.sim >= KNN_ACCEPT and all(n.vector != v for v, _, _ in raw):
                    raw.append((n.vector, min(0.90, 0.4 + 0.6 * n.sim), "knn"))

        # پلهٔ ۳ — LLM روی نامزدهای باقی‌مانده
        cands = [n.vector for n in self.knn.top(lang, s, k=LLM_CANDIDATES)]
        if cands:
            for vid, p in self.llm.classify(lang, s, cands).items():
                if all(vid != v for v, _, _ in raw):
                    raw.append((vid, p, "llm"))

        out: list[Coding] = []
        for vid, p, method in raw:
            fam = vid.split(".")[0]
            gate = self.gates.state(fam, lang)
            if gate == "closed":
                continue
            pc = self.cal.apply(fam, lang, p)
            out.append(Coding(vid, fam, round(p, 3), pc, method,
                              abstained=pc < self.floor, gate=gate))
        return sorted(out, key=lambda c: -c.p_calibrated)

    def as_record(self, item_id: str, lang: str, text: str) -> dict:
        codings = self.code(lang, text)
        return {
            "item_id": item_id, "lang": lang,
            "cascade_version": CASCADE_VERSION,
            "rules_version": rules.RULES_VERSION,
            "floor": self.floor,
            "codings": [asdict(c) for c in codings],
            "abstained": all(c.abstained for c in codings) if codings else True,
            "accepted": [c.vector for c in codings if not c.abstained],
        }

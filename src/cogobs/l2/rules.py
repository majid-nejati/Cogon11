"""مرحلهٔ ۱ آبشار: قواعد واژگانی/الگویی برای V1, V4, V5. نسخه: 1"""
import re
from dataclasses import dataclass

RULES_VERSION = "1"

# هر الگو: (شناسهٔ بردار، نگارهٔ جستجو، وزن)
_RAW: list[tuple[str, str, float]] = [
    # --- V1 آستانهٔ حسی-ادراکی ---
    ("V1.1", r"\b(هر|كل)\s+\d+\s*(دقیقه|ساعت|دقيقة|ساعة)", 0.9),
    ("V1.1", r"\b(every|each)\s+\d+\s*(min|minute|hour)s?\b", 0.9),
    ("V1.1", r"(اعلان|إشعار|notification)", 0.5),
    ("V1.2", r"(\d+\s*(ویدئو|فيديو|video))", 0.8),
    ("V1.2", r"(همزمان|معا|same time|at once)", 0.4),
    ("V1.3", r"(هر ماه|كل شهر|every month|drifted)", 0.7),
    ("V1.4", r"(نویز|نویز پس زمینه|ضجيج|noise|hiss)", 0.7),
    ("V1.5", r"(240p|1080p|کیفیت|جودة|quality)", 0.5),
    # --- V4 سوگیری و اکتشافی ---
    ("V4.1", r"(قبلا|سابقا|used to be|قبلاً)", 0.8),
    ("V4.1", r"\b\d+\s*(٪|%)\s*(بود|سابقا|before)", 0.6),
    ("V4.2", r"(دیروز|أمس|yesterday)", 0.5),
    ("V4.3", r"(می دانستیم|كنا نعرفه|we knew)", 0.8),
    ("V4.4", r"(فقط موفق|الناجحين فقط|only the winners)", 0.8),
    ("V4.5", r"(اقتصاددان|اقتصادي|economist)", 0.7),
    ("V4.6", r"(از دست می دهی|تخسر|lose it)", 0.8),
    ("V4.6", r"(اگر امروز|إن لم|miss it)", 0.5),
    # --- V5 هیجان و احساس ---
    ("V5.1", r"(قربانی|الضحية|victim)", 0.9),
    ("V5.2", r"(ظلم|ظلم صارخ|injustice)", 0.9),
    ("V5.3", r"(در خطر|في خطر|at risk|existence)", 0.8),
    ("V5.4", r"(نجات|الخلاص|deliverance|salvation)", 0.8),
    ("V5.5", r"(مثل بچه|كالأطفال|like children|تحقیر)", 0.7),
    ("V5.6", r"(یادش به خیر|أيام زمان|those were the years|nostalg)", 0.8),
]

RULES = {v: [(re.compile(p), w) for vv, p, w in _RAW if vv == v]
         for v in {r[0] for r in _RAW}}


@dataclass(frozen=True)
class Hit:
    vector: str
    weight: float


def apply(text: str) -> list[Hit]:
    """text باید از قبل با پروفایل search نرمال شده باشد."""
    hits = []
    for vid, pats in RULES.items():
        for pat, w in pats:
            if pat.search(text):
                hits.append(Hit(vid, w))
    return sorted(hits, key=lambda h: -h.weight)


def family_hit_count(hits: list[Hit], family: str) -> int:
    return sum(1 for h in hits if h.vector.startswith(family + "."))

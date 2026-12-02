"""مرحلهٔ ۳ آبشار: طبقه‌بند LLM با decoding مقید. نسخه: 1"""
from typing import Protocol


class LLMBackend(Protocol):
    def classify(self, lang: str, text: str,
                 candidates: list[str]) -> dict[str, float]: ...


class MockLLM:
    """بدون شبکه: از امتیاز لنگرها به‌عنوان پیشین استفاده می‌کند،
    سپس با نویز قطعی، رفتار «مطمئن ولی گاهی خطا» را شبیه‌سازی می‌کند."""

    def __init__(self, embedder):
        self.embedder = embedder

    def classify(self, lang, text, candidates):
        vec = self.embedder.embed(lang, text)
        idx = {v: i for i, v in enumerate(self.embedder.ids)}
        out = {}
        for c in candidates:
            s = vec[idx[c]] if c in idx else 0.0
            out[c] = round(min(0.95, max(0.05, 0.35 + 0.6 * s)), 3)
        return out


class HttpLLM:
    """LLM محلی؛ candidates به‌صورت enum مقید می‌شوند."""

    def __init__(self, url: str):
        self.url = url

    def classify(self, lang, text, candidates):
        import json, urllib.request
        req = urllib.request.Request(
            self.url,
            data=json.dumps({"lang": lang, "text": text,
                             "enum": candidates}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return {k: float(v) for k, v in json.loads(r.read()).items()
                    if k in candidates}

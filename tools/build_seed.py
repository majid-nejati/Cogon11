"""پیکرهٔ بذر را از تاکسونومی می‌سازد: ۷۶ بردار × ۳ زبان = ۲۲۸ ردیف."""
import json
from cogobs import normalize
from cogobs.taxonomy.loader import load

with open("data/seed_corpus.jsonl", "w", encoding="utf-8") as f:
    for vid, v in load()._v.items():
        for lang in ("fa", "ar", "en"):
            f.write(json.dumps({
                "vector": vid, "lang": lang,
                "text": normalize.search(lang, v.exemplars[lang])
            }, ensure_ascii=False) + "\n")
print("۲۲۸ ردیف بذر ساخته شد")

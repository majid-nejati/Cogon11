"""مجموعهٔ طلای شبیه‌سازی‌شده. classifier را با توزیع بتا مدل میکند."""
import csv, json, random, sys

SEED = 20260203


def main(src: str, out: str) -> None:
    rng = random.Random(SEED)
    rows = []
    for line in open(src, encoding="utf-8"):
        d = json.loads(line)
        pos = bool(d["vectors"])
        base = (0.55 + 0.40 * rng.betavariate(5, 2)) if pos \
               else (0.05 + 0.40 * rng.betavariate(2, 5))
        p = min(0.99, max(0.01, base + rng.gauss(0, 0.12)))
        rows.append((d["id"], d["lang"], round(p, 3), int(pos)))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "lang", "p", "is_positive"])
        w.writerows(rows)
    print(f"{len(rows)} ردیف نوشته شد → {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

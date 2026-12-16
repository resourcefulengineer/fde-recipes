"""
Our version. Read it after you've had a go, not before.

Four decisions, each from something Hana said on the call.
"""
import random
import re

LRI, PDI = "\u2066", "\u2069"  # left-to-right isolate: the run reads left to right inside Arabic
NUM = r"\d+(?:\.\d+)?"
DIMS = re.compile(rf"{NUM}\s*[x×]\s*{NUM}(?:\s*[x×]\s*{NUM})?\s*(?:cm|mm|m)\b", re.I)
RANGE = re.compile(r"\b\d+\s*-\s*\d+(?:\s*(?:cm|mm|m|kg)\b)?(?!-)", re.I)
QTY = re.compile(rf"\b{NUM}\s*(?:cm|mm|m|kg|l|w)\b", re.I)
CODE = re.compile(r"\b[A-Z]{2,3}-\d{2,5}(?:-[A-Z0-9]{1,3})?\b")
TOP_SELLERS = 5


def _brands(glossary):
    terms = [row["term"] for row in glossary if row["type"] == "brand"]
    return sorted(terms, key=len, reverse=True)


def _protect(text, brands):
    """Swap what must not change for {{n}} tags the engine leaves alone."""
    kept = []

    def tag(value, isolate):
        kept.append(LRI + value + PDI if isolate else value)
        return "{{%d}}" % (len(kept) - 1)

    # Decision 3: codes and sizes stay exactly as on the English page, and read left to
    # right inside the Arabic. Codes first, so SK-3301 isn't read as a range.
    text = CODE.sub(lambda m: tag(m.group(), True), text)
    for rx in (DIMS, RANGE, QTY):
        text = rx.sub(lambda m: tag(m.group(), True), text)
    # Decision 1: brands from the glossary, any case except all lower: "oasis" is a word,
    # "Oasis" and "OASIS" are the brand.
    for term in brands:
        text = re.sub(rf"\b{re.escape(term)}\b",
                      lambda m: m.group() if m.group().islower() else tag(m.group(), False), text, flags=re.I)
    return text, kept


def _restore(text, kept):
    return re.sub(r"\{\{(\d+)\}\}", lambda m: kept[int(m.group(1))], text)


def _english_left(text):
    bare = re.sub(LRI + ".*?" + PDI, "", text)
    return re.findall(r"[A-Za-z]{3,}", bare)


def translate_page(page, mt, glossary):
    brands = _brands(glossary)
    out, issues = {"id": page["id"]}, []
    for field in ("title", "description"):
        masked, kept = _protect(page[field], brands)
        ar = _restore(mt.translate(masked), kept)
        # Decision 2: the engine hands English back without saying so. Check every field.
        left = [w for w in _english_left(ar) if not any(w.lower() in b.lower() for b in brands)]
        if left:
            issues.append(f"{field} not translated: {' '.join(left[:4])}")
        if "{{" in ar:
            issues.append(f"{field} lost a protected term")
        out[f"{field}_ar"] = ar
    out["status"] = "hold" if issues else "publish"
    out["issues"] = issues
    return out


def translate_batch(pages, mt, glossary):
    return [translate_page(p, mt, glossary) for p in pages]


def plan_review(results, pages, budget):
    # Decision 4: two people, sixty pages a day, so spend them where it matters. Held
    # pages first, then best sellers, then one spot check per category, seeded so a
    # re-run picks the same pages.
    held = [r["id"] for r in results if r["status"] == "hold"]
    top = [p["id"] for p in sorted(pages, key=lambda p: p["rank"]) if p["rank"] <= TOP_SELLERS]
    plan = list(dict.fromkeys(held + top))
    rnd = random.Random(len(pages))
    for cat in sorted({p["category"] for p in pages}):
        rest = [p["id"] for p in pages if p["category"] == cat and p["id"] not in plan]
        if rest:
            plan.append(rnd.choice(rest))
    return plan[:budget]

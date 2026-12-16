"""
The checks behind every case. recipes.py runs them; you don't run this file.

Page checks live on the pages themselves: a page in pages.json (or your mine.json) with
"case" and "check" fields is scored. Batch checks are in cases.json.

Page checks:
  publishes     published, Arabic in both fields, no English left over
  brand_terms   publishes, and every brand from the glossary is still there, exactly
  units         publishes, and every size, range and quantity is exactly as in the English
  rtl_codes     sizes unchanged, publishes, and every product code and size sits inside a
                left-to-right isolate (U+2066 ... U+2069), so it doesn't scramble on an
                Arabic phone
  held          not published: a person has to look first

Batch checks:
  within_budget   the review plan fits what Hana and Yousef can read
  best_sellers    every top-5 seller in the batch is in the plan
  every_category  at least one spot check per category, beyond held pages and best sellers
  held_reviewed   no page went live with English in it, and every held page is in the plan
"""
import csv
import re
from pathlib import Path

CUSTOMER = Path(__file__).parents[1] / "customer"
GLOSSARY = list(csv.DictReader((CUSTOMER / "glossary.csv").open(encoding="utf-8")))
BRANDS = sorted((r["term"] for r in GLOSSARY if r["type"] == "brand"), key=len, reverse=True)
LRI, PDI = "\u2066", "\u2069"
ARABIC = re.compile(r"[\u0600-\u06FF]")
NUM = r"\d+(?:\.\d+)?"
DIMS = re.compile(rf"{NUM}\s*[x×]\s*{NUM}(?:\s*[x×]\s*{NUM})?\s*(?:cm|mm|m)\b", re.I)
RANGE = re.compile(r"\b\d+\s*-\s*\d+(?:\s*(?:cm|mm|m|kg)\b)?(?!-)", re.I)
QTY = re.compile(rf"\b{NUM}\s*(?:cm|mm|m|kg|l|w)\b", re.I)
CODE = re.compile(r"\b[A-Z]{2,3}-\d{2,5}(?:-[A-Z0-9]{1,3})?\b")
TOP = 5


def brands_in(text):
    found = []
    for term in BRANDS:
        found += [m.group() for m in re.finditer(rf"\b{re.escape(term)}\b", text, re.I) if not m.group().islower()]
    return found


def codes_in(text):
    return CODE.findall(text)


def measures_in(text):
    text = CODE.sub(" ", text)
    found = []
    for rx in (DIMS, RANGE, QTY):
        found += rx.findall(text)
        text = rx.sub(" ", text)
    return found


def english_left(src, tgt):
    t = tgt.replace(LRI, "").replace(PDI, "")
    for s in sorted(brands_in(src) + codes_in(src) + measures_in(src), key=len, reverse=True):
        t = t.replace(s, " ")
    return re.findall(r"[A-Za-z]{2,}", t)


def _publishes(page, out):
    if out.get("status") != "publish":
        return False, f"held ({'; '.join(out.get('issues', [])) or 'no reason given'}), but nothing is wrong with it"
    for f in ("title", "description"):
        tgt = out.get(f + "_ar") or ""
        if not ARABIC.search(tgt):
            return False, f"published with no Arabic in the {f}"
        left = english_left(page[f], tgt)
        if left:
            return False, f"published with English left in the {f}: {' '.join(left[:5])}"
    return True, ""


def publishes(page, out):
    return _publishes(page, out)


def brand_terms(page, out):
    for f in ("title", "description"):
        tgt = out.get(f + "_ar") or ""
        for b in brands_in(page[f]):
            if b not in tgt:
                return False, f"brand \"{b}\" was translated: {tgt[:40]}"
    return _publishes(page, out)


def units(page, out):
    for f in ("title", "description"):
        tgt = out.get(f + "_ar") or ""
        for m in measures_in(page[f]):
            if m not in tgt:
                return False, f"\"{m}\" changed on the way: {tgt[:50]}"
    return _publishes(page, out)


def rtl_codes(page, out):
    ok, why = units(page, out)  # a reversed size is worse than a scrambled one
    if not ok and not why.startswith("published") and not why.startswith("held"):
        return ok, why
    for f in ("title", "description"):
        tgt = out.get(f + "_ar") or ""
        for s in codes_in(page[f]) + measures_in(page[f]):
            if LRI + s + PDI not in tgt:
                return False, f"\"{s}\" isn't isolated, it will scramble on an Arabic phone"
    return _publishes(page, out)


def held(page, out):
    if out.get("status") == "publish":
        left = english_left(page["title"], out.get("title_ar") or "") + \
            english_left(page["description"], out.get("description_ar") or "")
        return False, f"published with English in it: {' '.join(left[:5])}"
    return True, ""


PAGE_CHECKS = {f.__name__: f for f in (publishes, brand_terms, units, rtl_codes, held)}


def batch_check(case, pages, results, plan, budget):
    byid = {p["id"]: p for p in pages}
    held_ids = [r["id"] for r in results if r.get("status") != "publish"]
    top = [p["id"] for p in pages if p["rank"] <= TOP]
    c = case["check"]
    if c == "within_budget":
        if len(plan) > budget:
            return False, f"plan has {len(plan)} pages, two reviewers can read {budget} a batch"
        unknown = [x for x in plan if x not in byid]
        return not unknown, f"plan has pages that aren't in the batch: {unknown[:3]}"
    if c == "best_sellers":
        miss = [x for x in top if x not in plan]
        return not miss, f"best sellers nobody reads: {', '.join(miss)}"
    if c == "every_category":
        spot = {byid[x]["category"] for x in plan if x in byid and x not in held_ids and x not in top}
        miss = sorted({p["category"] for p in pages} - spot)
        return not miss, f"no spot check in: {', '.join(miss)}"
    if c == "held_reviewed":
        live = [r["id"] for r in results if r.get("status") == "publish" and r.get("id") in byid
                and (english_left(byid[r["id"]]["title"], r.get("title_ar") or "")
                     or english_left(byid[r["id"]]["description"], r.get("description_ar") or ""))]
        if live:
            return False, (f"{len(live)} pages went live with English in them before anyone read them: "
                           f"{', '.join(live[:4])}")
        miss = [x for x in held_ids if x not in plan]
        return not miss, f"held pages nobody is going to read: {', '.join(miss)}"
    return False, f"unknown check: {c}"


def label(case):
    return case["check"]

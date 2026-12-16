"""
The translation pipeline. This is the file you change.

recipes.py hands you a batch of product pages, the translation engine, and the glossary,
and scores what comes back. A real batch is two hundred pages a day; the evals use forty.

translate_batch returns one result per page:

    {"id": "SK-P1001", "title_ar": "...", "description_ar": "...",
     "status": "publish" or "hold", "issues": ["why it's held", ...]}

"publish" goes straight to the Arabic site. "hold" waits for a person.

plan_review returns the page ids a person reads this batch, at most `budget` of them.
Hana would tell you who those people are: python3 recipes.py 14 call
"""


def translate_page(page, mt, glossary):
    return {
        "id": page["id"],
        "title_ar": mt.translate(page["title"]),
        "description_ar": mt.translate(page["description"]),
        "status": "publish",
        "issues": [],
    }


def translate_batch(pages, mt, glossary):
    """glossary is a list of rows from glossary.csv: {"term", "type", "note"}."""
    return [translate_page(p, mt, glossary) for p in pages]


def plan_review(results, pages, budget):
    """Which pages does a person read? Today: all of them."""
    return [r["id"] for r in results]

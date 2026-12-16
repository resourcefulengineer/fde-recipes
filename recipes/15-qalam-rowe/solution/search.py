"""
Our version. Read it after you've had a go, not before.

Four decisions, each from something Fiona said on the call.
"""


def can_see(user, matter, walls):
    w = walls.get(matter)
    if w is None:
        return False  # a matter the register doesn't know: closed until someone says otherwise
    # Decision 2: a screen beats everything, open matters included. Chen came from the
    # firm on the other side of Atlas.
    if user in w.get("screened", []):
        return False
    # Decision 1: a walled matter is its team. Partners aren't exempt, Sameer included.
    if w.get("walled"):
        return user in w.get("team", [])
    return True


def search(user, query, index, walls, users):
    # Decision 3: the live register, not the index's 2am permissions. Walls go up
    # mid-afternoon, the moment a conflict check clears.
    mine = [h for h in index.search(query)["hits"] if can_see(user, h["matter"], walls)]
    results = []
    for h in mine:
        # Decision 4: margin notes name other matters. Lawyers open the document for notes.
        snippet = h["snippet"].split("  Note: ")[0]
        results.append({"doc_id": h["doc_id"], "title": h["title"], "snippet": snippet})
    # The count and the empty message only ever describe what this person can see.
    # "No results" must read the same whether nothing matched or everything was walled.
    n = len(results)
    return {"results": results, "total": n,
            "message": "No results." if n == 0 else f"{n} result{'s' if n != 1 else ''}."}

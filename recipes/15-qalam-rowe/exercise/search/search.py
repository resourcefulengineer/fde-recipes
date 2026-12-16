"""
The clause finder. This is the file you change.

search(user, query, index, walls, users) is called for every search a lawyer runs.
Return what they see:

    {"results": [{"doc_id": "D-07", "title": "...", "snippet": "..."}, ...],
     "total": 1,
     "message": "1 result."}

index is the vendor's search index (exercise/customer/search_index.py), rebuilt at 2am.
walls is the conflicts register as it is right now (walls.json). users is users.json.

The vendor's index comes with permissions, and this uses them. Fiona would tell you why
that isn't enough: python3 recipes.py 15 call
"""


def search(user, query, index, walls, users):
    found = index.search(query)
    # The vendor works out who can open what. Use it.
    mine = [h for h in found["hits"] if "*" in h["acl"] or user in h["acl"]]
    hidden = found["total"] - len(mine)
    if not mine:
        message = "No results."
        if hidden:
            message += f" {hidden} match{'es' if hidden != 1 else ''} in matters you can't access."
    else:
        message = f"Showing {len(mine)} of {found['total']} results."
    return {
        "results": [{"doc_id": h["doc_id"], "title": h["title"], "snippet": h["snippet"]} for h in mine],
        "total": found["total"],
        "message": message,
    }

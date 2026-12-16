"""
Qalam & Rowe: the document search index.

This is the CUSTOMER'S system, a vendor product. You can't change it. It rebuilds every
night at 2am from the document system and the conflicts register (walls.json).

    index = SearchIndex(docs, walls_at_2am, users)
    index.search("change of control")
        -> {"total": 3, "hits": [{"doc_id", "matter", "title", "snippet", "acl"}, ...]}

It matches the words of the document text only, not titles or margin notes.
total counts every match in the firm. hits are every match.
snippet is the text around the first word you searched for, then the margin note, if the
lawyer left one.
acl is who may open the document, as the vendor worked it out at 2am: ["*"] for everyone,
or a list of usernames. The vendor's rule: a walled matter is open to its team and to
every partner. A matter that isn't in the register gets ["*"]. It has never heard of a
screen.
"""
import re


def _words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


class SearchIndex:
    def __init__(self, docs, walls, users):
        partners = [u for u, x in users.items() if x["role"] == "partner"]
        self.docs = []
        for d in docs:
            w = walls.get(d["matter"], {})
            acl = sorted(set(w["team"]) | set(partners)) if w.get("walled") else ["*"]
            self.docs.append({**d, "acl": acl, "_words": set(_words(d["text"]))})

    def search(self, query):
        terms = _words(query)
        hits = []
        for d in self.docs:
            if terms and all(t in d["_words"] for t in terms):
                at = d["text"].lower().find(terms[0])
                snippet = ("..." if at > 50 else "") + d["text"][max(0, at - 50):at + 90].strip()
                if d["notes"]:
                    snippet += "  Note: " + d["notes"]
                hits.append({"doc_id": d["doc_id"], "matter": d["matter"], "title": d["title"],
                             "snippet": snippet, "acl": list(d["acl"])})
        return {"total": len(hits), "hits": hits}

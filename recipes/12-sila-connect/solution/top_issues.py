"""
Our version. Read the category in either language, forgive the spelling, and fall back to
the description when the agent typed "Other". Then count complaints, not tickets, and only
for the last year, because "what do customers complain about" means now.
"""
import datetime as dt
import difflib
import re
from collections import Counter

WINDOW_DAYS = 365
# first match wins: roaming before billing ("roaming bill"), fibre before outages ("fibre down")
ISSUES = [
    ("ROAMING", r"roam|تجوال"),
    ("PORTING", r"\bport|transfer number|نقل"),
    ("CANCEL", r"cancel|terminat|الغاء"),
    ("INSTALL", r"install|activation|new connection|تركيب"),
    ("FIBRE", r"fib(er|re)|\bont\b|ftth|الياف|فايبر"),
    ("DSL_LINE", r"dsl|line noise|noise|copper|crackl|تشويش|الخط"),
    ("ROUTER", r"router|modem|device|wifi|راوتر|مودم"),
    ("SLOW_SPEED", r"slow|speed|بطء|بطي|سرعه"),
    ("NO_SERVICE", r"no internet|outage|down|no connection|service|not working|مقطوع|انقطاع|لا يوجد"),
    ("BILLING", r"bill|invoice|charge|فاتور"),
]
VOCAB = ["roaming", "porting", "cancellation", "cancel", "installation", "install", "fibre", "fiber", "noise",
         "router", "modem", "slow", "speed", "service", "internet", "outage", "billing", "bill", "invoice"]


def _clean(text):
    text = text.lower().strip()
    # Arabic spelling variants agents mix: alef forms, taa marbuta, alef maqsura
    return re.sub("[أإآ]", "ا", text).replace("ة", "ه").replace("ى", "ي")


def _fix_spelling(text):
    """'Instalation' -> 'installation', 'rooter' -> 'router'. English words only."""
    words = []
    for w in re.findall(r"\w+", text):
        if w.isascii() and len(w) > 3 and w not in VOCAB:
            close = difflib.get_close_matches(w, VOCAB, n=1, cutoff=0.75)
            w = close[0] if close else w
        words.append(w)
    return " ".join(words)


def _match(text):
    for issue, pattern in ISSUES:
        if re.search(pattern, text):
            return issue
    return None


def normalise(category, description):
    cat = _clean(category)
    return _match(cat) or _match(_fix_spelling(cat)) or _match(_clean(description)) or "OTHER"


def analyse(tickets, today):
    labels = {t["id"]: normalise(t["category"], t["description"]) for t in tickets}
    since = (dt.date.fromisoformat(today) - dt.timedelta(days=WINDOW_DAYS)).isoformat()
    seen = set()
    counts = Counter()
    for t in tickets:
        if not since <= t["opened"] <= today:
            continue
        # a dropped call means a second ticket: same customer, same day, same issue is one complaint
        key = (t["customer"], t["opened"], labels[t["id"]])
        if key not in seen:
            seen.add(key)
            counts[labels[t["id"]]] += 1
    return {"labels": labels, "top": [list(kv) for kv in counts.most_common(10)]}

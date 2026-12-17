"""
Our version. Read it after you've had a go, not before.

Three decisions, each from something Biju said.
"""
import csv
import json
from datetime import timedelta, timezone
from pathlib import Path

TOOL = Path(__file__).parents[1] / "exercise" / "tool"
STRINGS = json.loads((TOOL / "strings.json").read_text())
with open(TOOL.parent / "customer" / "data" / "stores.csv", newline="") as f:
    LANG = {int(r["store_id"]): r["tablet_lang"] for r in csv.DictReader(f)}

# Decision 1: buttons, not a text box. Gloves, a shared tablet, a queue at the door.
# And always a way out: a question that blocks reporting makes the problem worse.
OPTIONS = ("opt_no_pin", "opt_scan_fails", "opt_too_slow", "opt_no_time", "opt_skip")
MUSCAT = timezone(timedelta(hours=4))


def prompt_for(store_id, screen):
    # Decision 2: the store's own tablet language. The night crew reads Malayalam or Hindi.
    lang = LANG.get(store_id, "en")
    s = STRINGS.get(lang, STRINGS["en"])
    return {"question": s["why_stop"], "options": [s[k] for k in OPTIONS], "free_text": False, "lang": lang}


def record(store_id, screen, choice, session, now_utc):
    # Decision 3: no names. The login is always the manager's, so "user" would be wrong
    # anyway, and staff told Biju they'd stop if it looked like ranking.
    return {"store_id": store_id, "screen": screen, "reason": OPTIONS[choice],
            "local_time": now_utc.astimezone(MUSCAT).isoformat(timespec="seconds")}

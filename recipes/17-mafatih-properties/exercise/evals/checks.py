"""
The checks behind every lead. recipes.py runs them; you don't run this file.

A lead is a message and the language of the desk it should reach:

    {"id": "M01", "lang": "AR", "group": "mine", "msg": "salam, kam el ijar?"}

Every lead is one check: did detect() send it to the right desk? Then one check per
desk: does it get at least 9 in 10 of its leads? A detector that's great on average and
sends half the Russian leads to English fails the Russian desk.
"""
DESK = {"AR": "ar", "EN": "en", "RU": "ru", "HI": "hi"}
NAMES = {"ar": "Arabic", "en": "English", "ru": "Russian", "hi": "Hindi"}
BAR = 0.9


def check_lead(lead, got):
    want = DESK[lead["lang"]]
    if got == want:
        return True, ""
    return False, f"sent to the {NAMES.get(got, got)} desk, should be {NAMES[want]}"


def per_desk(leads, outcomes):
    rows = []
    for code in ("AR", "EN", "RU", "HI"):
        mine = [ok for lead, ok in zip(leads, outcomes) if lead["lang"] == code]
        if not mine:
            continue
        share = sum(mine) / len(mine)
        rows.append({"lang": code, "ok": share >= BAR,
                     "why": f"{NAMES[DESK[code]]} desk gets {sum(mine)} of its {len(mine)} leads ({share:.0%}), needs 90%"})
    return rows

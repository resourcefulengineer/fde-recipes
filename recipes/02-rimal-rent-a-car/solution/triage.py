"""
Our version. Read it after you've had a go, not before.

Five decisions, each from something said on the call.
"""

# Divya: the vendor's light score under 0.5 means the photo is useless. In the dark the
# model sees dents in shadows and misses real ones, so a dark photo can neither flag nor clear.
LIGHT_MIN = 0.5

# The vendor says 0.5 is damage. True for paint.
FLAG_AT = 0.5

# Divya: the model is weak on glass. Chips come out at 0.3 or 0.4. Any glass, not just the
# windscreen.
GLASS_FLAG_AT = 0.3
GLASS = ("windscreen", "window", "glass", "mirror glass")

# Hamad: smaller than a two dirham coin is wear and tear, it's in the contract. Not for
# glass: a chip spreads.
MIN_SIZE_CM = 2.0

# Divya: staff skip a side when the car's parked against a wall. Can't clear what nobody saw.
REQUIRED = ("front", "rear", "left", "right", "windscreen")


def _glass(region):
    return any(g in region.lower() for g in GLASS)


def _norm(region):
    return " ".join(region.lower().replace("-", " ").split())


def triage(ret):
    on_sheet = {_norm(d["region"]) for d in ret.get("checkout_damage", [])}
    hits, dark, why = [], [], []
    for p in ret["photos"]:
        if p["light"] < LIGHT_MIN:
            dark.append(p)
            continue
        glass = _glass(p["region"])
        if p["damage_score"] < (GLASS_FLAG_AT if glass else FLAG_AT):
            continue
        if not glass and p["size_cm"] < MIN_SIZE_CM:
            continue
        # Hamad: half of all disputes are damage already on the checkout sheet.
        if _norm(p["region"]) in on_sheet:
            continue
        hits.append(p)

    missing = [x for x in REQUIRED if x not in {p["panel"] for p in ret["photos"]}]
    if hits:
        why.append("likely new damage: " + ", ".join(f"{p['region']} ({p['id']})" for p in hits))
        if dark or missing:
            why.append("and some photos can't be read, check those too")
        return {"decision": "flag", "photos": [p["id"] for p in hits], "reason": "; ".join(why)}
    if dark:
        why.append("too dark to judge: " + ", ".join(p["panel"] for p in dark))
    if missing:
        why.append("no photo of: " + ", ".join(missing))
    if why:
        return {"decision": "person", "photos": [p["id"] for p in dark], "reason": "; ".join(why)}
    return {"decision": "clear", "photos": [], "reason": "no new damage in any photo, all in good light"}

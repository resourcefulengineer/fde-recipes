"""
The checks behind every return. recipes.py runs them; you don't run this file.

A case is a few lines of JSON:

    {"id": "M01", "group": "glass_chips", "return": "RT-4111", "expect": "flag",
     "flag_photos": ["RT-4111-WI"]}

"return" names a return in customer/returns.json. For one of your own, put the whole
return in "return_data" instead. "expect" is clear, flag or person. For a flag, list the
photos that show new damage in "flag_photos": the person at the counter walks to those.
"""

PANELS = ("front", "rear", "left", "right", "windscreen")

WHY = {
    ("clear", "flag"): "flagged a car with no new chargeable damage: that's a customer dispute",
    ("clear", "person"): "sent a clean car in good light to a person: slows the counter for nothing",
    ("flag", "clear"): "cleared a car with new damage: the next renter finds it, and we pay",
    ("flag", "person"): "the damage is clear in good light: should be flagged, not sent for a look",
    ("person", "clear"): "cleared a car nobody could see properly",
    ("person", "flag"): "flagged from a photo that can't be trusted: a likely dispute",
}


def run_case(case, ret, out):
    if not isinstance(out, dict) or out.get("decision") not in ("clear", "flag", "person"):
        return False, "triage must return a dict with decision clear, flag or person"
    got, want = out["decision"], case["expect"]
    rid = ret.get("return_id", case["id"])
    if got != want:
        why = WHY.get((want, got), f"expected {want}, got {got}")
        unseen = [x for x in PANELS if x not in {p["panel"] for p in ret["photos"]}]
        if (want, got) == ("person", "clear") and unseen:
            why = f"cleared a car with no photo of the {', '.join(unseen)}: nobody looked"
        return False, f"{rid}: {why}"
    if want in ("flag", "person") and not str(out.get("reason", "")).strip():
        return False, f"{rid}: no reason given: the person at the counter needs to know what to look at"
    if want == "flag":
        photos = set(out.get("photos") or [])
        wrong = []
        missing = [p for p in case.get("flag_photos", []) if p not in photos]
        if missing:
            wrong.append(f"didn't point at the photo with the damage: {', '.join(missing)}")
        on_sheet = {d["region"].lower() for d in ret.get("checkout_damage", [])}
        old = [p["id"] for p in ret["photos"] if p["id"] in photos and p["region"].lower() in on_sheet]
        if old:
            wrong.append(f"pointed at damage already on the checkout sheet: {', '.join(old)}")
        if wrong:
            return False, "; ".join(wrong)
    return True, ""

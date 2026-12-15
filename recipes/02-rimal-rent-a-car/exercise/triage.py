"""
Return-photo triage for Rimal Rent-a-Car. This file and evals/mine.json are what you change.

When a car comes back, the branch takes five photos (front, rear, left, right, windscreen)
and sends them to the vendor's damage model. You don't run that model: its output for
every photo is already in customer/returns.json. Per photo you get:

    damage_score   0 to 1, how sure the model is there's damage
    light          0 to 1, the vendor's lighting-quality score for the photo
    region         where on the car the model thinks the damage is
    size_cm        the model's estimate of the damage's longest side

Each return also has checkout_damage: what the counter wrote on the sheet at pickup.

triage() decides what happens before the customer leaves the counter:

    "clear"    hand the keys over, nothing to talk about
    "flag"     likely new damage: a person walks round the car with the customer now.
               List the photos that show it.
    "person"   the photos can't settle it: a person inspects the car before it's cleared

Nothing here charges anyone. A person decides every charge.
"""

# The vendor's advice: "anything over 0.5 is damage".
FLAG_AT = 0.5


def triage(ret):
    hits = [p for p in ret["photos"] if p["damage_score"] >= FLAG_AT]
    if hits:
        return {"decision": "flag", "photos": [p["id"] for p in hits],
                "reason": "damage score over threshold: " + ", ".join(p["region"] for p in hits)}
    return {"decision": "clear", "photos": [], "reason": "no damage found"}

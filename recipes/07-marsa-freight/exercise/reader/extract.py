"""
Reads one customs declaration, as text from the OCR, and decides where it goes. This is
the file you change.

The contractor wrote this against the demo scans. It reads every one of them. Run
`python3 recipes.py 07 eval` to see how it does on a real week.

read_document(text) returns:

    {"route": "auto" or "review",
     "fields": {"declaration_no": "4471023301", "date": "2025-11-03",   # Gregorian, ISO
                "hs_code": "84713000",                                  # digits only
                "value": 45200.0, "currency": "SAR", "weight_kg": 820.5},
     "why": "for review: what a person should look at"}

"auto" goes straight into Marsa's clearance system. "review" goes to a person on Huda's
team, who re-keys it. A wrong document sent "auto" is the expensive mistake.
"""
import re

FIELDS = ("declaration_no", "date", "hs_code", "value", "currency", "weight_kg")


def _find(pattern, text):
    m = re.search(pattern, text)
    return m.groups() if m else None


def extract(text):
    """Pull the six fields out of the OCR text. None for anything not found."""
    out = dict.fromkeys(FIELDS)

    m = _find(r"Declaration No:\s*([0-9]+)", text)
    if m:
        out["declaration_no"] = m[0]

    # TODO: dates. This assumes day/month/year, Gregorian. Ask Huda what the scans really say.
    m = _find(r"Date:\s*([0-9]{2})/([0-9]{2})/([0-9]{4})", text)
    if m:
        out["date"] = f"{m[2]}-{m[1]}-{m[0]}"

    m = _find(r"HS Code:\s*([0-9.]+)", text)
    if m:
        out["hs_code"] = m[0].replace(".", "")

    m = _find(r"Value:\s*([0-9,]+\.[0-9]{2})\s*([A-Z]{3})", text)
    if m:
        out["value"] = float(m[0].replace(",", ""))
        out["currency"] = m[1]

    m = _find(r"Gross weight:\s*([0-9,]+\.?[0-9]*)", text)
    if m:
        out["weight_kg"] = float(m[0].replace(",", ""))
    return out


def read_document(text):
    fields = extract(text)
    # TODO: decide when a person should look at this instead. Right now nothing goes to review.
    return {"route": "auto", "fields": fields, "why": ""}

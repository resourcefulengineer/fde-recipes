"""
Complaint categories for the regulator's return. This is the file you change.

IT wired it up in July, when the regulator's new categories came in: the vendor model
gives the old category, and IT's mapping table turns it into the new one.

classify(complaint) returns one category code. complaint looks like:

    {"id": "C0001", "received": "2026-01-04", "closed": "2026-01-19",
     "channel": "branch", "text": "My account was frozen without notice..."}

The categories, old and new, are in exercise/customer/categories.md.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
vendor = fde_lib.load("r10_vendor", HERE / "vendor_model.py")
MAPPING = json.loads((HERE.parent / "customer" / "mapping.json").read_text())
NEW_SCHEME_FROM = "2026-07-01"


def classify(complaint):
    label, confidence = vendor.predict(complaint["text"])
    # the CRM's date field is the date the case was closed
    if complaint["closed"] >= NEW_SCHEME_FROM:
        return MAPPING[label]
    return label

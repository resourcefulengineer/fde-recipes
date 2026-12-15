"""
How each scanned declaration is scored. recipes.py runs this; you don't run this file.

A case is a few lines of JSON:

    {"id": "M01", "check": "date_conflict", "doc": "D17.txt", "route": "review"}
    {"id": "M02", "check": "hijri_date", "text": "...OCR text...", "route": "auto",
     "fields": {"declaration_no": "...", "date": "2025-11-18", "hs_code": "...",
                "value": 1.0, "currency": "SAR", "weight_kg": 1.0}}

"doc" is a file in exercise/customer/scans/ (or exercise/evals/nextbatch/ for that mode).
"text" puts the OCR text in the case itself, which is easier for your own. "route" is
where the document should go. For "auto", every field in "fields" must match. "check" is
just the label the failure is grouped under.
"""
from pathlib import Path

HERE = Path(__file__).parent
FOLDERS = (HERE.parent / "customer" / "scans", HERE / "nextbatch")


def text_of(case):
    if "text" in case:
        return case["text"]
    for folder in FOLDERS:
        if (folder / case["doc"]).exists():
            return (folder / case["doc"]).read_text()
    raise FileNotFoundError(case["doc"])


def _same(want, got):
    if isinstance(want, float):
        try:
            return abs(float(got) - want) < 0.005
        except (TypeError, ValueError):
            return False
    return got == want


def run_case(case, out):
    route = (out or {}).get("route")
    if route not in ("auto", "review"):
        return False, f"route must be 'auto' or 'review', got {route!r}"
    if case["route"] == "review":
        if route == "auto":
            return False, "should have gone to a person, went straight into the system instead"
        return True, ""
    if route == "review":
        return False, "clean document sent to a person: someone re-keys it for nothing"
    got = out.get("fields") or {}
    wrong = [f"{k} {got.get(k)!r}, expected {v!r}" for k, v in case["fields"].items() if not _same(v, got.get(k))]
    if wrong:
        return False, "went in wrong: " + "; ".join(wrong[:2])
    return True, ""


def label(case):
    return case["check"]

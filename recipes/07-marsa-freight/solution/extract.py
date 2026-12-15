"""
Our version. Read the fields in either language and either digit set, turn every date
into Gregorian, and send anything we're not sure of to Huda's team with a reason.
"""
import datetime
import json
import re
from pathlib import Path

FIELDS = ("declaration_no", "date", "hs_code", "value", "currency", "weight_kg")
HIJRI = json.loads((Path(__file__).parents[1] / "exercise" / "customer" / "hijri_months.json").read_text())

# Arabic-Indic and Persian digits, and the Arabic thousands and decimal marks
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹\u066c\u066b", "01234567890123456789,.")

LABELS = {
    "declaration_no": r"رقم البيان|declaration no",
    "hijri_or_date": r"^\s*(التاريخ|date)\s*(/\s*date\s*)?$",
    "gregorian": r"الميلادي|gregorian",
    "hs_code": r"البند الجمركي|hs code",
    "value": r"القيمة|value",
    "weight_kg": r"الوزن|weight",
}
CURRENCY = [(r"\bSAR\b|ريال|ر\.س", "SAR"), (r"\bUSD\b|دولار", "USD"), (r"\bAED\b|درهم", "AED")]
# all three are pegged, so a fixed rate is fine for a threshold
TO_SAR = {"SAR": 1.0, "USD": 3.75, "AED": 1.021}
CONFIDENCE_FLOOR = 0.8
HIGH_VALUE_SAR = 1_000_000


def _lines(text):
    """{label text: value text} for every 'label: value' line."""
    out = {}
    for line in text.translate(DIGITS).splitlines():
        if ":" in line and not line.startswith("#"):
            key, val = line.split(":", 1)
            out[key.strip().lower()] = val.strip()
    return out


def _get(lines, field):
    for key, val in lines.items():
        if field == "hijri_or_date":
            if re.search(r"التاريخ|date", key) and not re.search(LABELS["gregorian"], key):
                return val
        elif re.search(LABELS[field], key):
            return val
    return None


def _number(s):
    m = re.search(r"\d[\d,]*(\.\d+)?", s or "")
    return float(m.group(0).replace(",", "")) if m else None


def parse_date(s):
    """Any date off a scan -> datetime.date, or None. Year can come first (OCR reads
    Arabic lines right to left). Day always comes before month on these documents."""
    if not s or "?" in s:
        return None
    parts = [int(p) for p in re.findall(r"\d+", s)]
    if len(parts) != 3:
        return None
    if parts[0] > 31:
        y, m, d = parts
    else:
        d, m, y = parts
    if 1300 < y < 1600 or "هـ" in s:
        start = HIJRI.get(f"{y}-{m:02d}")
        if not start:
            return None
        return datetime.date.fromisoformat(start) + datetime.timedelta(days=d - 1)
    try:
        return datetime.date(y, m, d)
    except ValueError:
        return None


def read_document(text):
    lines = _lines(text)
    why = []
    conf = re.search(r"confidence:\s*([\d.]+)", text)
    if conf and float(conf.group(1)) < CONFIDENCE_FLOOR:
        why.append(f"OCR confidence {conf.group(1)}, likely a phone photo")

    raw = {f: _get(lines, f) for f in ("declaration_no", "hijri_or_date", "gregorian", "hs_code", "value", "weight_kg")}
    for f, v in raw.items():
        if v and "?" in v:
            why.append(f"unreadable character in {f}")

    fields = dict.fromkeys(FIELDS)
    if raw["declaration_no"]:
        fields["declaration_no"] = re.sub(r"\D", "", raw["declaration_no"]) or None
    if raw["hs_code"] and "?" not in raw["hs_code"]:
        fields["hs_code"] = re.sub(r"\D", "", raw["hs_code"]) or None

    main = parse_date(raw["hijri_or_date"])
    greg = parse_date(raw["gregorian"])
    if main and greg and main != greg:
        why.append(f"dates disagree: {main} and {greg}, probably an amended declaration")
    date = main or greg
    fields["date"] = date.isoformat() if date else None

    if raw["value"] and "?" not in raw["value"]:
        fields["value"] = _number(raw["value"])
        for pattern, code in CURRENCY:
            if re.search(pattern, raw["value"]):
                fields["currency"] = code
                break
    if raw["weight_kg"]:
        fields["weight_kg"] = _number(raw["weight_kg"])

    missing = [f for f, v in fields.items() if v is None]
    if missing:
        why.append("couldn't read " + ", ".join(missing))
    if fields["value"] and fields["currency"]:
        sar = fields["value"] * TO_SAR[fields["currency"]]
        if sar > HIGH_VALUE_SAR:
            why.append(f"about SAR {sar:,.0f}: Huda signs off anything over a million")

    return {"route": "review" if why else "auto", "fields": fields, "why": "; ".join(why)}

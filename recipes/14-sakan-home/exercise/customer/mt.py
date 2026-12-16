"""
Sakan Home: the translation engine.

This is the CUSTOMER'S vendor. The contract is signed and paid for a year. You can't
change it, and you can't swap it this quarter.

    mt.translate(text) -> Arabic text

Like most machine translation APIs, anything inside {{ }} is left exactly as it is:
"{{0}} sofa" comes back as "{{0}} أريكة". That's the only switch it has.

This stand-in is offline and word for word, so the Arabic grammar is rough. A real engine
writes better Arabic. It makes the same mistakes on the things that matter here, and so
does this one:

  - brand names are words, so it translates them: "Cloud Nine" becomes "cloud" and "nine"
  - sizes come back with the numbers in reverse order: "220 x 95 cm" becomes "95 × 220"
  - ranges too: "3-5 days" becomes "5-3"
  - a sentence it isn't sure about comes back in English, unchanged, with no warning
"""
import re

WORDS = {
    "a": "", "an": "", "the": "", "of": "", "is": "", "are": "", "by": "",
    "and": "و", "with": "مع", "in": "في", "for": "لـ", "from": "من", "to": "إلى", "this": "هذا",
    "within": "خلال", "every": "كل", "per": "لكل",
    "sofa": "أريكة", "bed": "سرير", "chair": "كرسي", "table": "طاولة", "lamp": "مصباح",
    "cushion": "وسادة", "cushions": "وسائد", "pillow": "مخدة", "duvet": "لحاف", "sheet": "شرشف", "sheets": "شراشف",
    "set": "طقم", "frame": "إطار", "cover": "غطاء", "covers": "أغطية", "rug": "سجادة",
    "mattress": "مرتبة", "headboard": "لوح رأس", "desk": "مكتب", "shelf": "رف", "mirror": "مرآة",
    "oak": "بلوط", "linen": "كتان", "cotton": "قطن", "velvet": "مخمل", "wood": "خشب",
    "wool": "صوف", "jute": "جوت", "metal": "معدن", "brass": "نحاس", "glass": "زجاج",
    "solid": "صلب", "soft": "ناعم", "firm": "متين", "medium": "متوسط", "natural": "طبيعي",
    "grey": "رمادي", "white": "أبيض", "beige": "بيج", "pink": "وردي", "blue": "أزرق",
    "green": "أخضر", "gold": "ذهبي", "black": "أسود", "sand": "رملي",
    "cloud": "سحابة", "nine": "تسعة", "desert": "صحراء", "rose": "وردة", "palm": "نخلة",
    "breeze": "نسيم", "golden": "ذهبي", "hour": "ساعة", "oasis": "واحة", "night": "ليل",
    "sky": "سماء", "sea": "بحر",
    "king": "كينغ", "queen": "كوين", "single": "مفرد", "double": "مزدوج", "seater": "مقاعد",
    "three": "ثلاثة", "two": "اثنان", "four": "أربعة",
    "floor": "أرضي", "bedside": "بجانب السرير", "dining": "طعام", "living": "معيشة",
    "room": "غرفة", "storage": "تخزين", "drawers": "أدراج", "legs": "أرجل", "shade": "غطاء مصباح",
    "size": "المقاس", "model": "الموديل", "delivery": "التوصيل", "days": "أيام", "weight": "الوزن",
    "height": "الارتفاع", "warranty": "ضمان", "years": "سنوات", "year": "سنة",
    "free": "مجاني", "assembly": "التركيب", "easy": "سهل", "included": "مشمول",
    "washable": "قابل للغسل", "machine": "بالغسالة", "removable": "قابل للإزالة",
    "dimmable": "قابل للتعتيم", "warm": "دافئ", "light": "ضوء", "bulb": "لمبة",
    "adjustable": "قابل للتعديل", "foam": "إسفنج", "memory": "ذاكرة", "springs": "نوابض",
    "pocket": "جيب", "layer": "طبقة", "thread": "خيط", "count": "عدد", "egyptian": "مصري",
    "handmade": "مصنوع يدويا", "range": "مجموعة", "colour": "اللون", "colours": "ألوان", "available": "متوفر",
    "ships": "يشحن", "capacity": "السعة", "power": "القدرة", "water": "ماء", "outdoor": "خارجي",
}
UNITS = {"cm": "سم", "mm": "مم", "m": "م", "kg": "كغ", "l": "لتر", "w": "واط"}
NUM = r"\d+(?:\.\d+)?"
DIMS = re.compile(rf"({NUM})\s*[x×]\s*({NUM})(?:\s*[x×]\s*({NUM}))?\s*(cm|mm|m)\b", re.I)
RANGE = re.compile(r"\b(\d+)\s*-\s*(\d+)\b(?!-)")
QTY = re.compile(rf"\b({NUM})\s*(cm|mm|m|kg|l|w)\b", re.I)
CODE = re.compile(r"\b[A-Z]{2,3}-\d{2,5}(?:-[A-Z0-9]{1,3})?\b")


def _sentence(s):
    end = s[-1] if s[-1:] in (".", "!", "?") else ""
    body = s[:-1] if end else s
    keep = {}

    def stash(text):
        key = f"\x00{len(keep)}\x00"
        keep[key] = text
        return key

    body = re.sub(r"\{\{\d+\}\}", lambda m: stash(m.group()), body)
    body = CODE.sub(lambda m: stash(m.group()), body)
    body = DIMS.sub(lambda m: stash(" × ".join(reversed([g for g in m.groups()[:3] if g]))
                                     + " " + UNITS[m.group(4).lower()]), body)
    body = RANGE.sub(lambda m: stash(f"{m.group(2)}-{m.group(1)}"), body)
    body = QTY.sub(lambda m: stash(f"{m.group(1)} {UNITS[m.group(2).lower()]}"), body)
    words = re.findall(r"[A-Za-z]+", body)
    if any(w.lower() not in WORDS for w in words):
        return s  # not sure, so it hands the English back
    body = re.sub(r"[A-Za-z]+", lambda m: WORDS[m.group().lower()], body)
    body = re.sub(r"\s+", " ", body).strip()
    for key, text in keep.items():
        body = body.replace(key, text)
    return body + end


def translate(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(_sentence(p) for p in parts if p)

"""
Our version. Read it after you've had a go, not before.

Five decisions, each from something Natasha said on the call.
"""
import re

# Decision 1: if they say which language they want, that wins.
ASKS = [
    ("ar", r"\b(nitkallam|netkalam|natkalam|bel|bil|b)\s*3arabi\b|\b3arabi\b|\barabic please\b|بالعربي|نتكلم عربي|عربي لو سمحت"),
    ("ru", r"po-?russki|по-русски|на русском|\bin russian\b"),
    ("hi", r"\bhindi (me|mein|main)\b|\bin hindi\b|हिंदी में"),
    ("en", r"\b(speak|talk|write|reply|continue) (in )?english\b|\benglish please\b|по-английски|بالانجليزي"),
]

URDU = re.compile(r"[\u06CC\u06D2\u06A9\u0679\u0688\u0691\u06BA\u06BE\u06C1]")  # ی ے ک ٹ ڈ ڑ ں ھ ہ
ARABIC = re.compile(r"[\u0600-\u06FF]")
CYRILLIC = re.compile(r"[\u0400-\u04FF]")
DEVANAGARI = re.compile(r"[\u0900-\u097F]")

# Decision 2 and 3: Arabic, Hindi and Russian written in English letters. Common words,
# plus Arabizi's numbers-as-letters (3, 7, 2, 5) inside a word.
LATIN = {
    "ar": set("""salam salaam assalamu alaikum marhaba ahlan habibi habibti abghi abi aby ana enta inta fi fe feh kam
        shu sho wen wayn el al lel lil shaqa sha2a shaqqa villa ghuraf ghurfa ejar ijar inshallah
        mashallah ya ukhti mumkin momken b w 3ndi 3andi 3an 3ala bukra se3r so2al 7elw kwayes zain
        adawer ab3at awra2 saba7""".split()),
    "hi": set("""bhai bhaiya ji namaste mujhe mujhko hai hain chahiye kya kab kitna kitne aap aapke paas wala wali ke
        ki ka ko liye mein me pe par nahi haan dekhna dekh karna kar sakte hona na batao boliye
        theek sir madam ghar""".split()),
    "ru": set("""privet zdravstvuyte zdravstvuite dobry den vecher ishu ishchu kvartiru kvartira kvartiry skolko
        stoit hochu khochu kupit snyat villu villa mozhno pozvonit zavtra pozhaluysta nuzhno mne s v
        na i""".split()),
    "en": set("""hi hello hey good morning evening afternoon i im i'm am looking for a an the in to of and with is
        are do you have any please can could would like want need interested send me my our we us
        call apartment apartments flat villa villas townhouse studio office space bedroom bedrooms
        bed rent buy sale cash buyer budget year month price listing unit floor plan view sea ready
        move family school near someone thanks thank regards speak english""".split()),
}
ARABIZI = re.compile(r"^(?=.*[a-z])(?=.*[2357])[a-z0-9]+$")


def _requested(t):
    for lang, rx in ASKS:
        if re.search(rx, t, re.I):
            return lang
    return None


def detect(message):
    t = message.lower()
    asked = _requested(message)
    if asked:
        return asked
    # Decision 4: names, signatures and places don't count. Score words, not alphabets.
    body = re.split(r"\b(regards|thanks|thank you|best|cheers)\b|شكرا|спасибо,", message, flags=re.I)[0] or message
    scores = {"ar": 0.0, "en": 0.0, "ru": 0.0, "hi": 0.0}
    for word in re.findall(r"[\w']+", body):
        w = word.lower()
        if DEVANAGARI.search(w):
            scores["hi"] += 1
        elif CYRILLIC.search(w):
            scores["ru"] += 1
        elif ARABIC.search(w):
            # Decision 5: Urdu in Arabic letters goes to the Hindi desk. Rohit reads it.
            scores["hi" if URDU.search(w) else "ar"] += 1
            if URDU.search(w):
                scores["hi"] += 1  # one Urdu letter outweighs a shared word
        elif ARABIZI.match(w) and not w.isdigit() and not re.match(r"^\d+(bhk|k|br|m)?$", w):
            scores["ar"] += 1.5
        else:
            for lang in ("ar", "hi", "ru"):
                if w in LATIN[lang]:
                    scores[lang] += 1
            if w in LATIN["en"]:
                scores["en"] += 0.6  # English words turn up in every language's messages
    best = max(scores, key=lambda k: scores[k])
    return best if scores[best] > 0 else "en"

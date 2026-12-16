"""
Our version. Pick the scheme by the date the complaint was received. Work out the new
category first, because it's the finer one: fraud and app problems have their own now.
For the old scheme, fold them back the way the circular says. Read Arabic ourselves,
because the vendor model doesn't.
"""
import re
from pathlib import Path

import fde_lib

vendor = fde_lib.load("r10_vendor", Path(__file__).parents[1] / "exercise" / "classifier" / "vendor_model.py")
NEW_SCHEME_FROM = "2026-07-01"  # by date received, not closed
AR = re.compile(r"[\u0600-\u06FF]")

# checked in this order: fraud before cards, because fraud complaints mention cards
FRAUD = (r"did ?n.?o?t make|never made|not (me|mine)\b|unauthori[sz]ed|scam|fraud|phishing|cloned|tricked|fake|"
         r"\botp\b|pretend|claim(ed|ing) to be|someone (used|took|asked)|stolen|don.?t recogni[sz]e|"
         r"احتيال|نصب|لم أقم|لم أجر|لا أعرف|يدعي|نتحل|مزيف|سرق|رمز التحقق")
DIGITAL = (r"\bapp\b|online banking|internet banking|mobile banking|website|log ?in|logs? (me )?out|password|"
           r"تطبيق|الدخول|الإلكتروني")
ARABIC = [("CARDS", r"بطاق"), ("LENDING", r"قرض|الفائدة|السداد|تمويل"),
          ("FEES", r"رسوم|عمولة|خصم"), ("ACCOUNTS", r"حساب|كشف|إيداع|تحويل")]
OLD_TO_NEW = {"ACCOUNTS": "ACCOUNTS", "CARDS": "CARDS", "LOANS": "LENDING", "CHARGES": "FEES", "SERVICE": "SERVICE"}
NEW_TO_OLD = {"ACCOUNTS": "ACCOUNTS", "CARDS": "CARDS", "LENDING": "LOANS", "FEES": "CHARGES",
              "SERVICE": "SERVICE", "DIGITAL": "SERVICE"}


def new_category(text):
    if re.search(FRAUD, text, re.I):
        return "FRAUD"
    if re.search(DIGITAL, text, re.I):
        return "DIGITAL"
    if AR.search(text):
        for cat, pattern in ARABIC:
            if re.search(pattern, text):
                return cat
        return "SERVICE"
    return OLD_TO_NEW[vendor.predict(text)[0]]


def classify(complaint):
    text = complaint["text"]
    new = new_category(text)
    if complaint["received"] >= NEW_SCHEME_FROM:
        return new
    if new == "FRAUD":
        # the old scheme filed card fraud under cards and scams under accounts
        return "CARDS" if re.search(r"\bcards?\b|بطاق", text, re.I) else "ACCOUNTS"
    return NEW_TO_OLD[new]

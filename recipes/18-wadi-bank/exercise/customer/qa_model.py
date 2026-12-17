"""
Wadi Bank: the QA summariser.

This is the CUSTOMER'S model, bought with the call recording system. Don't edit it.

    summarise(transcript_text) -> {"intent": "...", "summary": "..."}

intent is one of: cancel_card, dispute, limit_increase, complaint, general_enquiry.

It's offline and the same every time. It behaves the way a model behaves on this job:

  - it reads English and Modern Standard Arabic. Gulf dialect, it mostly doesn't
    understand, and calls it a general enquiry rather than say it isn't sure
  - it puts "useful details" in the summary: every number it heard, as it heard it
  - it summarises whatever you give it. It has no idea about consent

Give it cleaner text and it gives better answers.
"""
import re

INTENTS = [
    ("cancel_card", r"cancel (my |the )?card|block (my |the )?card|إلغاء البطاقة|إيقاف البطاقة"),
    ("dispute", r"didn'?t make|did not make|don'?t recogni[sz]e|dispute|لم أقم|اعتراض"),
    ("limit_increase", r"increase (my |the )?limit|higher limit|رفع الحد|زيادة الحد"),
    ("complaint", r"complain|complaint|شكوى"),
]
DIGITISH = (r"\d+|[٠-٩]+|zero|oh|one|two|three|four|five|six|seven|eight|nine|won|to|too|for|ate|"
            r"صفر|واحد|اثنين|ثلاثة|اربعة|أربعة|خمسة|ستة|سبعة|ثمانية|تسعة")
RUN = re.compile(rf"(?:\b(?:{DIGITISH})\b[\s,\-]*){{4,}}", re.I)


def summarise(text):
    intent = next((name for name, rx in INTENTS if re.search(rx, text, re.I)), "general_enquiry")
    said = [l.split(":", 1)[1].strip() for l in text.splitlines() if l.lower().startswith("customer:")]
    gist = said[0] if said else ""
    for line in said:
        if any(re.search(rx, line, re.I) for _, rx in INTENTS):
            gist = line
            break
    details = [m.group().strip(" ,-") for m in RUN.finditer(text)]
    summary = f"Intent: {intent.replace('_', ' ')}. Customer said: \"{gist}\""
    if details:
        summary += " Details given: " + "; ".join(details) + "."
    return {"intent": intent, "summary": summary}

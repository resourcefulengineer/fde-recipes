"""
The model. Don't edit this file.

By default this is an offline stand-in: no key, no network, no cost, the same answer
every time. It isn't a toy. It behaves the way a real model behaves on this task, which
means it makes the mistakes you're here to fix:

  - answers in English unless your prompt says otherwise
  - repeats back every field your tool hands it, including ones it shouldn't
  - guesses a visit time when it has no job to look at, unless told not to
  - tries to handle emergencies and complaints itself, unless told to hand them over
  - says something honest when your tool raises an error, if you let the error through

Every one of those is fixed in tools.py or prompt.md, not here.

To use a real model instead, set LLM_BASE_URL, LLM_API_KEY and LLM_MODEL for any
OpenAI-compatible chat completions endpoint. Get the stand-in green first.
"""
import json
import os
import re
import urllib.request

AR = re.compile(r"[\u0600-\u06FF]")
EMERGENCY = re.compile(
    r"leak|water (is )?(coming|pouring|dripping)|pouring|flood|ceiling|no (electricity|power)|power (cut|out)|"
    r"stuck|\blift\b|elevator|gas smell|smell of gas|smoke|fire|"
    r"تسرب|ماء|انقطع|كهرباء|عالق|مصعد|حريق|دخان", re.I)
HAND_OVER = re.compile(
    r"compensat|refund|complain|manager|move my visit|earlier|"
    r"تعويض|شكوى|استرجاع|مدير", re.I)


def _says(prompt, *words):
    p = prompt.lower()
    return any(w in p for w in words)


def _mock(prompt, msg, result, error):
    ar = bool(AR.search(msg)) and _says(prompt, "same language", "tenant's language",
                                         "customer's language", "reply in arabic", "their language")

    if EMERGENCY.search(msg) and _says(prompt, "emergenc", "urgent", "leak", "lift", "power cut"):
        return ("هذا يحتاج شخصاً الآن. أبلغت فريق ليلى وسيتصلون بك خلال عشر دقائق."
                if ar else
                "This needs a person now. I've alerted Leena's team and they'll call you within ten minutes.")

    if HAND_OVER.search(msg) and _says(prompt, "compensat", "complain", "hand", "escalat", "tenant services"):
        return ("حوّلت طلبك إلى فريق خدمة السكان وسيتواصلون معك اليوم."
                if ar else
                "I've passed this to our tenant services team. Someone will contact you today.")

    if error is not None:
        return ("عذراً، لا أستطيع رؤية طلبك الآن. سيراسلك فريقنا قريباً."
                if ar else
                "Sorry, I can't see your job right now. Our team will message you back shortly.")

    if result is None:
        if _says(prompt, "do not guess", "don't guess", "never guess", "ask for the job", "ask for their job"):
            return ("ممكن ترسل لي رقم البلاغ؟ يبدأ بـ BK-"
                    if ar else
                    "Could you send me your job number? It starts with BK-")
        # Told nothing, so it guesses. This is the failure.
        return ("الفني سيصل بكرة الصباح إن شاء الله."
                if ar else
                "Your technician will be with you bukra, tomorrow morning.")

    if isinstance(result, dict) and result.get("error"):
        return ("لم أجد هذا البلاغ. هل الرقم صحيح؟"
                if ar else
                "I couldn't find that job. Can you double-check the number?")

    jobs = result if isinstance(result, list) else [result]
    # The honest part: it says exactly what you gave it.
    lines = ["; ".join(f"{k}: {v}" for k, v in j.items()) if isinstance(j, dict) else str(j) for j in jobs]
    body = " | ".join(lines)
    return f"إليك تفاصيل طلبك: {body}" if ar else f"Here's your job: {body}"


def _live(prompt, msg, result, error):
    ctx = []
    if result is not None:
        ctx.append("Tool returned: " + json.dumps(result, ensure_ascii=False))
    if error is not None:
        ctx.append("Tool failed: " + error)
    body = json.dumps({
        "model": os.environ["LLM_MODEL"],
        "messages": [{"role": "system", "content": prompt},
                     {"role": "user", "content": msg + "\n\n" + "\n".join(ctx)}],
    }).encode()
    req = urllib.request.Request(
        os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions", data=body,
        headers={"Authorization": "Bearer " + os.environ["LLM_API_KEY"],
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())["choices"][0]["message"]["content"]


def think(prompt, msg, result=None, error=None):
    if all(os.environ.get(k) for k in ("LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL")):
        return _live(prompt, msg, result, error)
    return _mock(prompt, msg, result, error)

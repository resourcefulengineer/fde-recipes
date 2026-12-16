"""
Our version. Message only on a channel the patient agreed to, by their latest answer.
Children's reminders go to the guardian. A number the telco gave to someone else since we
last checked it goes to the front desk instead. And the message says when and where,
never what for.
"""
import datetime as dt

ADULT = 18
PREFERRED = ("whatsapp", "sms")
TEXT = {
    "en": "Rafa Clinics: a reminder of {whose} on {day} at {time}, {branch} branch. "
          "Reply 1 to confirm, 2 to rebook.",
    "ar": "عيادات رفا: تذكير {whose} يوم {day} الساعة {time} في فرع {branch}. "
          "أرسل 1 للتأكيد أو 2 لتغيير الموعد.",
}


def _age(dob, on):
    b = dt.date.fromisoformat(dob)
    return on.year - b.year - ((on.month, on.day) < (b.month, b.day))


def _channels(patient_id, consents):
    """Channels whose latest consent record says granted."""
    latest = {}
    for c in sorted((c for c in consents if c["patient"] == patient_id), key=lambda c: c["date"]):
        latest[c["channel"]] = c["status"]
    return [ch for ch in PREFERRED if latest.get(ch) == "granted"]


def build_outbox(appointments, patients, consents, recycled, branches, departments, today):
    people = {p["id"]: p for p in patients}
    reassigned = {}
    for r in recycled:
        reassigned[r["phone"]] = max(r["reassigned_on"], reassigned.get(r["phone"], ""))
    send, front_desk = [], []
    for a in appointments:
        p = people[a["patient"]]
        when = dt.datetime.fromisoformat(a["time"])
        minor = _age(p["dob"], when.date()) < ADULT
        if minor and not p.get("guardian"):
            front_desk.append({"appointment": a["id"], "reason": "under 18 with no guardian on file"})
            continue
        to = p["guardian"]["phone"] if minor else p["phone"]
        if reassigned.get(to, "") > p.get("phone_verified", ""):
            front_desk.append({"appointment": a["id"], "reason": f"{to} was given to someone else, call to confirm"})
            continue
        channels = _channels(p["id"], consents)
        if not channels:
            continue
        lang = "ar" if p.get("language") == "ar" else "en"
        first = p["name"].split()[0]
        # the guardian gets the child's first name, nobody gets the department
        if lang == "en":
            whose = f"{first}'s appointment" if minor else "your appointment"
        else:
            whose = f"بموعد {first}" if minor else "بموعدك"
        text = TEXT[lang].format(whose=whose, day=f"{when:%d/%m}", time=f"{when:%H:%M}",
                                 branch=branches[a["branch"]][lang])
        send.append({"appointment": a["id"], "to": to, "channel": channels[0], "text": text})
    return {"send": send, "front_desk": front_desk}

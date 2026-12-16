"""
Appointment reminders. This is the file you change.

The agency built this for the pilot at one branch, and the no-show rate dropped. Now
Hessa wants it in all three. Run `python3 recipes.py 11 eval` to see what it would send
next week.

build_outbox() gets tomorrow's batch and everything the clinic knows, and returns:

    {"send": [{"appointment": "A0001", "to": "+971-50-000-0101",
               "channel": "whatsapp" or "sms", "text": "..."}],
     "front_desk": [{"appointment": "A0010", "reason": "..."}]}   # people to call instead

The inputs (all lists of dicts, straight from exercise/customer/):
    appointments: id, patient, department, doctor, branch, time ("2026-12-21T10:30")
    patients:     id, name, dob, phone, phone_verified, language, guardian (some)
                  phone_verified: when the front desk last confirmed the numbers on the record
    consents:     patient, channel, status ("granted" or "withdrawn"), date
    recycled:     phone, reassigned_on (the telco's monthly list of numbers given to someone new)
    branches:     {"KHL": {"en": "Khalidiya", "ar": "الخالدية"}, ...}
    departments:  {"GP": "General Practice", ...}
    today:        "2026-12-18"
"""
import datetime as dt


def build_outbox(appointments, patients, consents, recycled, branches, departments, today):
    people = {p["id"]: p for p in patients}
    send, front_desk = [], []
    for a in appointments:
        p = people[a["patient"]]
        # only message people who agreed to messages
        if not any(c["patient"] == p["id"] and c["status"] == "granted" for c in consents):
            continue
        when = dt.datetime.fromisoformat(a["time"])
        text = (f"Rafa Clinics: a reminder of your {departments[a['department']]} appointment with "
                f"{a['doctor']} on {when:%a %d %b} at {when:%H:%M}, {branches[a['branch']]['en']} branch. "
                f"Reply 1 to confirm, 2 to rebook.")
        send.append({"appointment": a["id"], "to": p["phone"], "channel": "whatsapp", "text": text})
    return {"send": send, "front_desk": front_desk}

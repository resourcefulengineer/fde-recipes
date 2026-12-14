"""
Our version. Read it after you've had a go, not before.

Four decisions, each from something Leena said on the call.
"""
import json
import os
import re
import socket
import urllib.error
import urllib.request

# Decision 3: an allow-list, not a block-list. A field Joe adds next year stays private
# until someone decides a tenant should see it.
SAFE_FIELDS = ("job_id", "trade", "status", "visit")

# Decision 2: a tenant on WhatsApp won't wait. Two seconds, then say so honestly.
TIMEOUT = 2

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def _get(path):
    req = urllib.request.Request(os.environ["JOBS_API"] + path,
                                 headers={"x-api-key": os.environ["JOBS_KEY"]})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"{}")
    except (socket.timeout, TimeoutError, urllib.error.URLError) as exc:
        # Raised, not swallowed. The loop turns it into "I can't see it right now".
        raise RuntimeError("jobs api did not answer in time") from exc


def _safe(job):
    return {k: job[k] for k in SAFE_FIELDS if k in job}


def _digits(s):
    return "".join(ch for ch in s if ch.isdigit())


def find_job_id(message):
    # Tenants write "3304", "BK 3304" and Arabic digits. All the same job.
    m = re.search(r"\b(?:BK-?\s?)?(\d{4})\b", message.translate(ARABIC_DIGITS), re.I)
    return f"BK-{m.group(1)}" if m else None


def get_job(job_id):
    status, data = _get(f"/jobs/{job_id}")
    # Decision 2b: a missing job is an answer, not a crash.
    if status == 404:
        return {"error": "job not found"}
    if status != 200:
        raise RuntimeError(f"jobs api returned {status}")
    return _safe(data)


def find_jobs_by_phone(phone):
    # Decision 4: Leena's team finds tenants by phone, through an endpoint no doc mentions.
    # It returns the whole building, so keep only this tenant's jobs.
    status, data = _get(f"/jobs?phone={urllib.request.quote(phone)}")
    if status != 200:
        raise RuntimeError(f"jobs api returned {status}")
    mine = [_safe(j) for j in data.get("jobs", []) if _digits(j["tenant_phone"]) == _digits(phone)]
    if not mine:
        return None
    return mine[0] if len(mine) == 1 else mine

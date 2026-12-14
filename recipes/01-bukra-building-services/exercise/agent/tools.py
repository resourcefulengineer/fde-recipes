"""
Your tools. This and prompt.md are the only files you change.

Four TODOs. Each one is something Leena would have told you, if you'd asked.
recipes.py sets JOBS_API and JOBS_KEY for you.
"""
import json
import os
import re
import urllib.error
import urllib.request


def _get(path, timeout=None):
    """GET from the customer's Jobs API. Returns (status_code, parsed_json)."""
    req = urllib.request.Request(os.environ["JOBS_API"] + path,
                                 headers={"x-api-key": os.environ["JOBS_KEY"]})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"{}")


def find_job_id(message):
    """Pull a job reference like BK-3301 out of a tenant's message. None if absent."""
    m = re.search(r"BK-?\s?(\d{4})", message, re.I)
    return f"BK-{m.group(1)}" if m else None


def get_job(job_id):
    """
    Look up one job.

    TODO 1: Call it. (Done for you, below.)

    TODO 2: Handle it being slow. The API sits on a 2012 scheduling system. Decide how
        long a tenant should wait, and what your caller sees when it doesn't answer.
        Also: what should happen when the job simply doesn't exist?

    TODO 3: Decide what to return. Look at the full response before you pass it on.
        The agent repeats whatever you hand it. Every field. To the tenant.
    """
    status, data = _get(f"/jobs/{job_id}")
    return data


def find_jobs_by_phone(phone):
    """
    Most tenants message on WhatsApp with no job number. You have the number they
    wrote from.

    TODO 4: Find their job without a job number. How does Leena's team do it today?
        Ask her: python3 recipes.py 01 call
        Return what the tenant should hear about (same rules as TODO 3), or None.
    """
    return None

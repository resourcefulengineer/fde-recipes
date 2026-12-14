"""
Bukra Building Services: the Jobs API.

This is the CUSTOMER'S system. You don't own it and you can't change it. Joe, their
whole IT department, bought it in 2012 and documented nothing.

    GET /health
    GET /jobs/{job_id}        header: x-api-key

recipes.py starts it for you on a free local port. You never run it by hand.
"""
import json
import sys
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

KEY = "bukra_team_key"
DATA = json.loads((Path(__file__).parent / "jobs.json").read_text())
SLOW = 4  # seconds. Long enough to notice, short enough that a run still finishes.

_calls = {"n": 0}


def _digits(s):
    return "".join(ch for ch in s if ch.isdigit())


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            return self._send(200, {"ok": True})
        if self.headers.get("x-api-key") != KEY:
            return self._send(401, {"error": "missing or invalid x-api-key"})

        # Mornings, 8 to 9, dispatch loads the day's board and everything crawls.
        # recipes.py turns this on with --peak. Every third call is slow.
        if os.environ.get("BUKRA_API_FAULT") == "morning":
            _calls["n"] += 1
            if _calls["n"] % 3 == 0:
                time.sleep(SLOW)

        if self.path.startswith("/jobs?"):
            return self._by_phone()
        if not self.path.startswith("/jobs/"):
            return self._send(404, {"error": "not found"})

        job_id = self.path.split("/jobs/", 1)[1].strip().upper()

        # Finance has this one locked over a disputed invoice. Reads wait for the lock.
        if job_id == "BK-3310":
            time.sleep(SLOW)

        job = DATA.get(job_id)
        if not job:
            return self._send(404, {"error": "job not found", "job_id": job_id})
        # Everything comes back. Every field. Every time.
        return self._send(200, {"job_id": job_id, **job})

    def _by_phone(self):
        # Not in any docs. Tenant services use it through the old desktop tool to find
        # tenants who have no job number:  GET /jobs?phone=+971-50-000-0101
        # It returns every job in that tenant's BUILDING, not just theirs. The agents
        # scroll to find the right one. Nobody remembers why it works like this.
        phone = parse_qs(urlparse(self.path).query).get("phone", [""])[0]
        mine = [j for j in DATA.values() if _digits(j["tenant_phone"]) == _digits(phone)]
        if not mine:
            return self._send(200, {"jobs": []})
        buildings = {j["building"] for j in mine}
        found = [{"job_id": jid, **j} for jid, j in DATA.items() if j["building"] in buildings]
        return self._send(200, {"jobs": found})


class _Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        # a caller that timed out and hung up is expected here, not a bug
        if not isinstance(sys.exc_info()[1], ConnectionError):
            super().handle_error(request, client_address)


def make_server(port=0):
    """Bound to localhost only. port=0 picks a free one."""
    return _Server(("127.0.0.1", port), Handler)

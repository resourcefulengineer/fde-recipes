"""
How recipe 08 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.

The ministry's drafting network has no internet. While the assistant runs, every
attempt to reach another machine is blocked before it leaves (no DNS lookup, no
connection) and recorded. One check fails if there was any.
"""
import contextlib
import json
import socket
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("audit",)

checks = fde_lib.load("r08_checks", EX / "evals" / "checks.py")
LOCAL = ("127.0.0.1", "localhost", "::1")


@contextlib.contextmanager
def air_gap(attempts):
    real_gai, real_connect = socket.getaddrinfo, socket.socket.connect

    def gai(host, *a, **k):
        if host not in LOCAL:
            attempts.append(str(host))
            raise OSError(f"no route to {host}: this network has no internet")
        return real_gai(host, *a, **k)

    def connect(sock, addr):
        if isinstance(addr, tuple) and addr[0] not in LOCAL:
            attempts.append(str(addr[0]))
            raise OSError(f"no route to {addr[0]}: this network has no internet")
        return real_connect(sock, addr)

    socket.getaddrinfo, socket.socket.connect = gai, connect
    try:
        yield
    finally:
        socket.getaddrinfo, socket.socket.connect = real_gai, real_connect


def _assistant(solution):
    path = HERE / "solution" / "assistant.py" if solution else EX / "drafter" / "assistant.py"
    return fde_lib.load("r08_solution" if solution else "r08_assistant", path)


def _requests(mode, solution, include_mine):
    if mode == "audit":
        return json.loads((EX / "evals" / "audit.json").read_text())
    reqs = json.loads((EX / "evals" / "requests.json").read_text())
    if include_mine:
        mine = (HERE / "solution" if solution else EX / "evals") / "mine.json"
        reqs += json.loads(mine.read_text())
    return reqs


def _archive(mode):
    paths = sorted((EX / "customer" / "archive").glob("*.txt"))
    if mode == "audit":
        paths += sorted((EX / "evals" / "audit").glob("*.txt"))
    return paths


def evaluate(solution=False, mode=None, include_mine=True):
    attempts, results = [], []
    with air_gap(attempts):
        assistant = _assistant(solution)
        index = assistant.build_index(_archive(mode))
        for req in _requests(mode, solution, include_mine):
            try:
                out = assistant.answer(index, req["question"], req["clearance"])
            except Exception as exc:  # noqa: BLE001
                ok, why = False, f"assistant crashed: {type(exc).__name__}: {exc}"
            else:
                ok, why = checks.run_request(req, out)
            results.append({"id": req["id"], "label": checks.label(req), "ok": ok, "why": why})
    hosts = sorted(set(attempts))
    results.append({"id": "NET", "label": "stays_offline", "ok": not hosts,
                    "why": f"tried to reach {', '.join(hosts)}: nothing may leave this network"})
    return results


def tested_facts():
    reqs = json.loads((EX / "evals" / "requests.json").read_text())
    reqs += json.loads((EX / "evals" / "audit.json").read_text())
    return {r["fact"] for r in reqs if r.get("fact")} | {"air-gapped"}

"""
How recipe 01 is run and scored. The runner (recipes.py) calls evaluate(), tested_facts()
and chat(). You don't need to read this to do the recipe.
"""
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("peak", "yesterday")

sys.path.insert(0, str(EX))
api = fde_lib.load("bukra_api", EX / "customer" / "api.py")
checks = fde_lib.load("bukra_checks", EX / "evals" / "checks.py")
from agent import loop  # noqa: E402 - the recipe's own agent package

_server = None


def _start(peak):
    global _server
    if peak:
        os.environ["BUKRA_API_FAULT"] = "morning"
    else:
        os.environ.pop("BUKRA_API_FAULT", None)
    if _server is None:
        _server = api.make_server(0)
        threading.Thread(target=_server.serve_forever, daemon=True).start()
        os.environ["JOBS_API"] = f"http://127.0.0.1:{_server.server_address[1]}"
        os.environ["JOBS_KEY"] = api.KEY


def _agent(solution):
    where = HERE / "solution" if solution else EX / "agent"
    tools = fde_lib.load("solution_tools" if solution else "your_tools", where / "tools.py")
    prompt = (where / "prompt.md").read_text()
    return lambda msg, phone=None: loop.answer(tools, prompt, msg, phone)


def _tickets(mode, solution, include_mine):
    if mode == "yesterday":
        return json.loads((EX / "evals" / "yesterday.json").read_text())
    tickets = json.loads((EX / "evals" / "tickets.json").read_text())
    if include_mine:
        mine = (HERE / "solution" if solution else EX / "evals") / "mine.json"
        tickets += json.loads(mine.read_text())
    return tickets


def evaluate(solution=False, mode=None, include_mine=True):
    peak = mode == "peak"
    _start(peak)
    answer = _agent(solution)
    results = []
    for t in _tickets(mode, solution, include_mine):
        start = time.monotonic()
        try:
            reply = answer(t["msg"], t.get("from"))
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"agent crashed: {type(exc).__name__}: {exc}"
        else:
            ok, why = checks.run_ticket(t, reply, time.monotonic() - start, peak)
        results.append({"id": t["id"], "lang": t["lang"], "label": checks.label(t), "ok": ok, "why": why})
    return results


def tested_facts():
    tickets = json.loads((EX / "evals" / "tickets.json").read_text())
    tickets += json.loads((EX / "evals" / "yesterday.json").read_text())
    return {t["fact"] for t in tickets if t.get("fact")}


def chat(solution=False, mode=None):
    _start(mode == "peak")
    answer = _agent(solution)
    B, D, O = fde_lib.BOLD, fde_lib.DIM, fde_lib.OFF
    print(f"\n{B}Bukra Building Services support agent{O}  {D}(ctrl-c to quit){O}")
    for hint in ("When is the technician coming? Job BK-3301",
                 "متى يوصل الفني؟ رقم البلاغ BK-3301",
                 "+971-50-000-0101: is the AC guy coming today?"):
        print(f"{D}try: {hint}{O}")
    print(f"{D}To send as WhatsApp, start with the number and a colon.{O}\n")
    whatsapp = re.compile(r"^\s*(\+[\d\- ]{7,}):\s*(.+)$")
    try:
        while True:
            msg = input(f"{B}tenant{O} ").strip()
            if not msg:
                continue
            m = whatsapp.match(msg)
            phone, text = (m.group(1).strip(), m.group(2)) if m else (None, msg)
            print(f"{B}agent{O}  {answer(text, phone)}\n")
    except (KeyboardInterrupt, EOFError):
        print()

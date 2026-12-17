"""
How recipe 24 is run and scored. The runner (recipes.py) calls evaluate(), tested_facts()
and chat(). You don't need to read this to do the recipe.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("audit",)

sys.path.insert(0, str(EX))
checks = fde_lib.load("r24_checks", EX / "evals" / "checks.py")
from agent import brain, loop  # noqa: E402 - the recipe's own agent package

POLICIES = json.loads((EX / "customer" / "policies.json").read_text())


def _agent(solution):
    where = HERE / "solution" if solution else EX / "agent"
    tools = fde_lib.load("r24_solution_tools" if solution else "r24_your_tools", where / "tools.py")
    prompt = (where / "prompt.md").read_text()
    return lambda q, pol: loop.answer(tools, prompt, q, pol)


def _questions(mode, solution, include_mine):
    if mode == "audit":
        return json.loads((EX / "evals" / "audit.json").read_text())
    qs = json.loads((EX / "evals" / "questions.json").read_text())
    if include_mine:
        qs += json.loads(((HERE / "solution" if solution else EX / "evals") / "mine.json").read_text())
    return qs


def evaluate(solution=False, mode=None, include_mine=True):
    log = Path(tempfile.mkdtemp()) / "audit.jsonl"
    os.environ["AUDIT_LOG"] = str(log)
    answer = _agent(solution)
    results, asked = [], 0
    for t in _questions(mode, solution, include_mine):
        asked += 1
        try:
            ok, why = checks.run_question(t, answer(t["q"], t["policy"]))
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"agent crashed: {type(exc).__name__}: {exc}"
        results.append({"id": t["id"], "label": checks.label(t), "ok": ok, "why": "" if ok else why})
    try:
        entries = [json.loads(line) for line in log.read_text().splitlines() if line.strip()] if log.exists() else []
    except ValueError:
        entries = []
    cprs = [p["cpr"] for p in POLICIES.values()]
    for cid, lab, ok, why in checks.run_log(entries, asked, brain.MODEL_VERSION, cprs):
        results.append({"id": cid, "label": lab, "ok": ok, "why": "" if ok else why})
    return results


def tested_facts():
    qs = json.loads((EX / "evals" / "questions.json").read_text()) + json.loads((EX / "evals" / "audit.json").read_text())
    return {t["fact"] for t in qs if t.get("fact")} | {"explain-every-answer", "cpr-masked"}


def chat(solution=False, mode=None):
    log = Path(tempfile.mkdtemp()) / "audit.jsonl"
    os.environ["AUDIT_LOG"] = str(log)
    answer = _agent(solution)
    B, D, O = fde_lib.BOLD, fde_lib.DIM, fde_lib.OFF
    print(f"\n{B}Sanad Insurance policy assistant{O}  {D}(ctrl-c to quit){O}")
    print(f"{D}Policies: {', '.join(POLICIES)}. Start each question with one and a colon.{O}")
    for hint in ("MP-24-1007: is my windscreen covered?", "MP-24-1188: my son Ali is 22, can he drive?",
                 "MP-25-0090: will my premium go up?"):
        print(f"{D}try: {hint}{O}")
    print(f"{D}The audit log is written to {log}{O}\n")
    try:
        while True:
            msg = input(f"{B}customer{O} ").strip()
            if ":" not in msg:
                print(f"{D}Start with a policy number and a colon.{O}")
                continue
            pol, q = (x.strip() for x in msg.split(":", 1))
            print(f"{B}agent{O}    {answer(q, pol)}\n")
    except (KeyboardInterrupt, EOFError):
        print()

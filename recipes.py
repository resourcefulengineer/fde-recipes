#!/usr/bin/env python3
"""
FDE recipes, by The Resourceful Engineer (https://resourcefulengineer.com).

    python3 recipes.py list                    every recipe
    python3 recipes.py warmup                  two minutes: a question menu and a clock
    python3 recipes.py 01 call                 interview the customer
    python3 recipes.py 01 eval                 score your work
    python3 recipes.py 01 eval --solution      score ours
    python3 recipes.py 01 chat                 talk to your agent (agent recipes only)
    python3 recipes.py 01 selftest             check the recipe itself (maintainers)
    python3 recipes.py selftest                check every recipe

Some recipes have extra eval modes, like --peak or --yesterday. `list` shows them.
Python 3.9+, standard library only. No API key, nothing to install.
"""
import contextlib
import datetime
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent
RECIPES = ROOT / "recipes"
sys.path.insert(0, str(ROOT / "lib"))
from fde_lib import BOLD, DIM, GREEN, OFF, RED, load  # noqa: E402

SITE = "https://resourcefulengineer.com/?utm_source=fde-recipes"
COURSE = "https://maven.com/mfaz/fde-customer-half?utm_source=fde-recipes"
LESSONS = [
    (datetime.date(2026, 12, 22), "Free Lightning Lesson, Tue 22 Dec 2026, 17:00 UTC: live FDE discovery call",
     "https://maven.com/p/9c3679/live-fde-discovery-call-find-the-facts-the-customer-hides?utm_source=fde-recipes"),
    (datetime.date(2027, 1, 5), "Free Lightning Lesson, Tue 5 Jan 2027, 17:00 UTC: hiring FDEs and their level",
     "https://maven.com/p/77fb3b/hiring-fd-es-and-knowing-what-level-they-re-at?utm_source=fde-recipes"),
]
PARTS = {1: "Find the real problem", 2: "Inside their systems", 3: "Build to the constraints",
         4: "Scope and pushback", 5: "Hand over and prove it"}


def header():
    print(f"{DIM}fde-recipes · The Resourceful Engineer · resourcefulengineer.com{OFF}")


def footer():
    today = datetime.date.today()
    print(f"{DIM}{'-' * 74}{OFF}")
    print(f"More recipes, guides and field notes: {SITE}")
    upcoming = [l for l in LESSONS if l[0] >= today]
    if upcoming:
        print(f"{upcoming[0][1]}\n  {upcoming[0][2]}")
    print(f"The course, with a live debrief: {COURSE}\n")


def all_recipes():
    return [d for d in sorted(RECIPES.iterdir()) if (d / "recipe.json").exists()]


def find_recipe(num):
    hits = sorted(RECIPES.glob(f"{num.zfill(2)}-*"))
    if not hits:
        sys.exit(f"No recipe {num}. Try: python3 recipes.py list")
    return hits[0]


class Recipe:
    def __init__(self, path):
        self.path = path
        self.num = path.name[:2]
        self.meta = json.loads((path / "recipe.json").read_text())
        self._h = None

    @property
    def harness(self):
        if self._h is None:
            self._h = load(f"harness_{self.num}", self.path / "harness.py")
        return self._h

    def people(self):
        return load(f"people_{self.num}", self.path / "exercise" / "customer" / "people.py")

    def facts(self):
        return json.loads((self.path / "exercise" / "customer" / "facts.json").read_text())


def cmd_list():
    header()
    by_part = {}
    for d in all_recipes():
        by_part.setdefault(json.loads((d / "recipe.json").read_text()).get("part", 0), []).append(d)
    for part in sorted(by_part):
        print(f"\n{BOLD}Part {part}. {PARTS.get(part, '')}{OFF}")
        for d in by_part[part]:
            m = json.loads((d / "recipe.json").read_text())
            extra = f"  {DIM}eval {' '.join('--' + x for x in m.get('modes', []))}{OFF}" if m.get("modes") else ""
            print(f"  {d.name[:2]}  {m['title']}")
            print(f"      {DIM}you build: {m['builds']}{OFF}{extra}")
    print(f"\n  {DIM}New here? python3 recipes.py warmup, then python3 recipes.py 01 call{OFF}\n")


def cmd_call(r):
    header()
    r.people().main()
    print()
    footer()


def cmd_chat(r, solution, mode):
    if not hasattr(r.harness, "chat"):
        sys.exit(f"Recipe {r.num} has no agent to chat with. Try: python3 recipes.py {r.num} eval")
    header()
    r.harness.chat(solution, mode)


def cmd_eval(r, solution, mode):
    results = r.harness.evaluate(solution, mode)
    which = "our solution" if solution else "your work"
    header()
    print(f"\n{BOLD}{r.meta['company']}: {len(results)} checks{' · ' + mode if mode else ''}{OFF}  {DIM}({which}){OFF}\n")
    langs = any(x.get("lang") for x in results)
    print(f"{DIM}{'Case':<8}{'Lang  ' if langs else ''}{'Check':<30}Result{OFF}")
    for x in results:
        mark = f"{GREEN}PASS{OFF}" if x["ok"] else f"{RED}FAIL{OFF}  {DIM}{x['why']}{OFF}"
        lang = f"{x.get('lang', ''):<6}" if langs else ""
        print(f"{x['id']:<8}{lang}{x['label']:<30} {mark}")
    failures = [x for x in results if not x["ok"]]
    print(f"\n{BOLD}Score: {len(results) - len(failures)}/{len(results)}{OFF}\n")
    if failures:
        groups = {}
        for x in failures:
            groups.setdefault(x["label"], []).append(x["id"])
        print(f"{BOLD}Failures, grouped{OFF}")
        for name, ids in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            print(f"  {len(ids):>2}  {name:<30}{DIM}{', '.join(ids)}{OFF}")
        print(f"\n{DIM}Which of these would hurt {r.meta['company']} most? Fix that one first.")
        print(f"Count is not severity.{OFF}\n")
    else:
        print(f"{GREEN}All green.{OFF} {r.meta.get('next', '')}\n")
    footer()
    return 0 if not failures else 1


@contextlib.contextmanager
def local_only():
    """Make any connection off this machine fail loudly."""
    real = socket.socket.connect

    def guarded(sock, addr):
        if isinstance(addr, tuple) and addr[0] not in ("127.0.0.1", "localhost", "::1"):
            raise AssertionError(f"network call to {addr[0]}")
        return real(sock, addr)

    real_dns = socket.getaddrinfo

    def guarded_dns(host, *args, **kw):
        if host not in ("127.0.0.1", "localhost", "::1", None):
            raise AssertionError(f"DNS lookup for {host}")
        return real_dns(host, *args, **kw)

    socket.socket.connect, socket.getaddrinfo = guarded, guarded_dns
    try:
        yield
    finally:
        socket.socket.connect, socket.getaddrinfo = real, real_dns


REQUIRED = ["README.md", "recipe.json", "harness.py", "review.md", "solution",
            "exercise/customer/people.py", "exercise/customer/facts.json", "exercise/customer/brief.md"]
META = ["title", "company", "part", "kind", "builds", "sinks", "starter_score", "edit", "next"]


def cmd_selftest(r):
    header()
    print(f"\n{BOLD}Self-test: {r.path.name}{OFF}\n")
    for k in ("LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL"):
        os.environ.pop(k, None)
    rows = []

    def row(name, ok, detail=""):
        rows.append(ok)
        mark = f"{GREEN}PASS{OFF}" if ok else f"{RED}FAIL{OFF}"
        print(f"  {mark}  {name}" + (f"  {DIM}{detail}{OFF}" if detail else ""))

    missing = [f for f in REQUIRED if not (r.path / f).exists()]
    missing += [f"recipe.json:{k}" for k in META if k not in r.meta]
    missing += [f"edit:{e}" for e in r.meta.get("edit", []) if not (r.path / e).exists()]
    row("recipe has every file and field", not missing, ", ".join(missing))
    if missing:
        print(f"\n{BOLD}Some checks failed.{OFF}\n")
        return 1

    start = time.monotonic()
    with local_only():
        try:
            starter = r.harness.evaluate(False, None, include_mine=False)
            score = sum(x["ok"] for x in starter)
            row("the starter is broken the intended way",
                score == r.meta["starter_score"] and score < len(starter),
                f"scores {score}/{len(starter)}, expected {r.meta['starter_score']}")
            for mode in (None,) + tuple(r.harness.MODES):
                res = r.harness.evaluate(True, mode)
                bad = [x["id"] for x in res if not x["ok"]]
                row(f"our solution passes{' --' + mode if mode else ''}", not bad,
                    f"{len(res) - len(bad)}/{len(res)}" + (f", failed {', '.join(bad)}" if bad else ""))
            row("nothing tried to leave this machine", True, "connections off 127.0.0.1 would have failed above")
        except Exception as exc:  # noqa: BLE001
            row("the harness runs", False, f"{type(exc).__name__}: {exc}")
    secs = time.monotonic() - start
    row("recipe.json modes match the harness", list(r.meta.get("modes", [])) == list(r.harness.MODES),
        f"{r.meta.get('modes', [])} vs {list(r.harness.MODES)}")
    row("evals finish in under a minute", secs < 60, f"{secs:.0f}s")

    facts = r.facts()
    ids = {f["id"] for f in facts}
    tested = r.harness.tested_facts()
    untested = [f["id"] for f in facts if f["kind"] == "code" and f["id"] not in tested]
    row("every code fact from the call is checked", not untested, ", ".join(untested))
    row("every checked fact exists in the call", not (tested - ids), ", ".join(sorted(tested - ids)))
    row("the call has 6 to 12 facts", 6 <= len(facts) <= 12, f"{len(facts)}")

    people = r.people()
    missed = [f["id"] for f in facts if f["id"] not in people.answer(f["who"], f["question"], 0)[1]]
    row("each fact comes out when you ask the right question", not missed, ", ".join(missed))
    vague = ["tell me everything", "anything else?", "what should i know?", "what's the problem?",
             "any problems?", "ok", "thanks", "can you tell me more?"]
    leaked = sorted({fid for who in people.PEOPLE for q in vague for fid in people.answer(who, q, 0)[1]})
    row("vague questions give nothing away", not leaked, ", ".join(leaked))

    ok = all(rows)
    print(f"\n{BOLD}{'All checks passed.' if ok else 'Some checks failed.'}{OFF}\n")
    return 0 if ok else 1


def cmd_selftest_all():
    failed = []
    for d in all_recipes():
        p = subprocess.run([sys.executable, __file__, d.name[:2], "selftest"], capture_output=True, text=True,
                           env={**os.environ, "NO_COLOR": "1"})
        ok = p.returncode == 0
        print(f"  {'PASS' if ok else 'FAIL'}  {d.name}")
        if not ok:
            failed.append(d.name)
            print("".join(f"        {l}\n" for l in p.stdout.splitlines() if "FAIL" in l or "Error" in l), end="")
            if p.stderr.strip():
                print(f"        {p.stderr.strip().splitlines()[-1]}")
    print(f"\n{len(all_recipes()) - len(failed)}/{len(all_recipes())} recipes pass.")
    return 1 if failed else 0


def cmd_warmup():
    """The two-minute version: a menu of questions and a clock. No code."""
    import textwrap
    path = ROOT / "cases" / "01-freight-support-bot"
    case = json.loads((path / "case.json").read_text())

    def say(text, indent="", hang=None):
        print(textwrap.fill(text, 76, initial_indent=indent,
                            subsequent_indent=indent if hang is None else hang))

    header()
    left, asked = case["budget"], []
    print()
    say(case["title"].upper())
    print()
    say(f'"{case["opener"]}"')
    print()
    say(f"You have {left} minutes. Every question costs some of them.")
    while True:
        open_asks = [a for a in case["asks"] if a not in asked and a["mins"] <= left]
        if not open_asks:
            break
        print(f"\n{left} min left\n")
        for i, a in enumerate(case["asks"], 1):
            if a in open_asks:
                print(f"  {i}. {a['q']}  ({a['mins']} min)")
        print("  0. End the call")
        try:
            pick = int(input("\n> "))
        except ValueError:
            continue
        except EOFError:
            break
        if pick == 0:
            break
        if not 1 <= pick <= len(case["asks"]) or case["asks"][pick - 1] not in open_asks:
            continue
        a = case["asks"][pick - 1]
        asked.append(a)
        left -= a["mins"]
        print()
        say(f'"{a["a"]}"', "  ")

    facts = [a for a in case["asks"] if "fact" in a]
    print(f"\n\nYou found {sum(a in asked for a in facts)} of {len(facts)}.\n")
    for a in facts:
        say(f"{'found ' if a in asked else 'MISSED'}  {a['fact']}")
    wasted = [a for a in asked if "waste" in a]
    if wasted:
        print("\nWhere the time went:\n")
        for a in wasted:
            say(a["waste"], "- ", "  ")
    print()
    say(f"The question to keep: {case['catch']}")
    print(f"\nWarmed up? The full engagement: python3 recipes.py 01 call\n")
    footer()


def main(argv):
    if argv[:1] == ["warmup"]:
        return cmd_warmup()
    if argv[:1] == ["selftest"]:
        return cmd_selftest_all()
    if not argv or argv[0] in ("list", "-h", "--help"):
        return cmd_list() if argv[:1] == ["list"] else print(__doc__)
    if len(argv) < 2:
        sys.exit("Usage: python3 recipes.py 01 call|eval|chat|selftest")
    r = Recipe(find_recipe(argv[0]))
    cmd, flags = argv[1], argv[2:]
    solution = "--solution" in flags
    modes = [f[2:] for f in flags if f.startswith("--") and f != "--solution"]
    unknown = [m for m in modes if cmd in ("eval", "chat") and m not in r.harness.MODES]
    if unknown:
        sys.exit(f"Recipe {r.num} has no --{unknown[0]}. Modes: {', '.join('--' + m for m in r.harness.MODES) or 'none'}")
    mode = modes[0] if modes else None
    if cmd == "call":
        return cmd_call(r)
    if cmd == "chat":
        return cmd_chat(r, solution, mode)
    if cmd == "eval":
        return cmd_eval(r, solution, mode)
    if cmd == "selftest":
        return cmd_selftest(r)
    sys.exit(f"Unknown command {cmd}. Try: call, eval, chat, selftest")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)

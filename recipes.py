#!/usr/bin/env python3
"""Play an FDE recipe: python3 recipes.py 01"""
import json
import sys
import textwrap
from pathlib import Path

CASES = Path(__file__).parent / "cases"
REPO = "https://github.com/resourcefulengineer/fde-recipes/tree/main/cases"
WRAP = 76


def say(text, indent=""):
    print(textwrap.fill(text, WRAP, initial_indent=indent, subsequent_indent=indent))


def find(num):
    hits = sorted(CASES.glob(f"{num.zfill(2)}-*"))
    if not hits:
        sys.exit(f"No case {num}. Try: python3 recipes.py list")
    return hits[0]


def list_cases():
    for d in sorted(CASES.iterdir()):
        title = json.loads((d / "case.json").read_text())["title"]
        print(f"{d.name[:2]}  {title}")


def play(path):
    case = json.loads((path / "case.json").read_text())
    left = case["budget"]
    asked = []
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
    found = [a for a in facts if a in asked]
    print(f"\n\nYou found {len(found)} of {len(facts)}.\n")
    for a in facts:
        mark = "found " if a in asked else "MISSED"
        say(f"{mark}  {a['fact']}")
    wasted = [a for a in asked if "waste" in a]
    if wasted:
        print("\nWhere the time went:\n")
        for a in wasted:
            print(textwrap.fill(a["waste"], WRAP, initial_indent="- ", subsequent_indent="  "))
    print()
    say(f"The question to keep: {case['catch']}")
    print(f"\nWrite-up: {REPO}/{path.name}")
    print("We run this live, free: https://maven.com/p/9c3679/live-fde-discovery-call-find-the-facts-the-customer-hides?utm_source=fde-recipes\n")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "list":
        list_cases()
    else:
        play(find(sys.argv[1]))

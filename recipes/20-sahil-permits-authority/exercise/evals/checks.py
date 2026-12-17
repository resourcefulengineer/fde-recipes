"""
The engine behind every check in this recipe. recipes.py runs it; you don't run this file.

These checks are shallow on purpose. They read your document for structure (the sections,
the length) and for whether the facts from the call are in it. They can't tell whether the
customer would sign it. That needs a review: say "Review my recipe 20" in Claude Code.

A check is a few lines of JSON, in checks.json, or your own in mine.json:

    {"id": "M01", "label": "mine", "section": "Out of scope", "line": "real estate",
     "need": ["template|valuation"], "why": "Say why real estate waits."}

  section    a heading to look under (a regex). Leave it out to read the whole document.
  section_name  what to call that section when it's missing
  line       a regex. Passes if one bullet or paragraph that matches it has everything in need.
  need       regexes that must all appear (case doesn't matter)
  never      regexes that must not appear
  at_least   [regex, n]: the regex must match at least n times
  max_words  a word limit
  max_headings  a limit on the number of headings
  top_words  read only the first n words, like a busy reader does
  why        what to tell you when it fails. why_line and why_never are optional extras.

HTML comments (<!-- like this -->) are ignored, so notes to yourself don't count.
"""
import re

FLAGS = re.I | re.M
WORD = re.compile(r"[A-Za-z0-9\u0600-\u06FF][\w'%.,/-]*")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
ITEM = re.compile(r"^\s*([-*+]|\d+[.)]|\|)\s")


def strip(md):
    return re.sub(r"<!--.*?-->", "", md, flags=re.S)


def words(text):
    return WORD.findall(re.sub(r"[#*_`>|]", " ", text))


def headings(md):
    return [m.group(2) for m in (HEADING.match(l) for l in md.splitlines()) if m]


def section(md, pattern):
    """The body under the first heading that matches, up to the next heading at its level or above."""
    lines = md.splitlines()
    for i, line in enumerate(lines):
        m = HEADING.match(line)
        if m and re.search(pattern, m.group(2), FLAGS):
            level, body = len(m.group(1)), []
            for nxt in lines[i + 1:]:
                h = HEADING.match(nxt)
                if h and len(h.group(1)) <= level:
                    break
                body.append(nxt)
            return "\n".join(body)
    return None


def items(text):
    """Bullets, numbered items, table rows and paragraphs, each with its continuation lines."""
    out, cur = [], []
    for line in text.splitlines():
        if not line.strip():
            if cur:
                out.append(" ".join(cur))
            cur = []
        elif ITEM.match(line) and cur:
            out.append(" ".join(cur))
            cur = [line.strip()]
        else:
            cur.append(line.strip())
    if cur:
        out.append(" ".join(cur))
    return out


def whole(text, m):
    """The match widened to whole words, so a stem like "productiv" reads as "productivity"."""
    a, b = m.start(), m.end()
    while a > 0 and text[a - 1].isalnum():
        a -= 1
    while b < len(text) and text[b].isalnum():
        b += 1
    return text[a:b].strip()


def run(spec, md):
    """Returns (passed, why_it_failed)."""
    text = strip(md)
    why = spec.get("why", "check failed")
    if "max_headings" in spec:
        n = len(headings(text))
        if n > spec["max_headings"]:
            return False, f"{n} headings. A reader skims at most {spec['max_headings']}"
    if "top_words" in spec:
        text = " ".join(text.split()[:spec["top_words"]])
    if spec.get("section"):
        body = section(text, spec["section"])
        if body is None:
            name = spec.get("section_name", spec["section"])
            return False, spec.get("why_section") or f"no \"{name}\" section"
        text = body
    if "max_words" in spec:
        n = len(words(text))
        if n > spec["max_words"]:
            return False, f"{n} words, the limit is {spec['max_words']}. {spec.get('why', '')}".strip()
    said = []
    for p in spec.get("never", []):
        m = re.search(p, text, FLAGS)
        if m and whole(text, m).lower() not in (s.lower() for s in said):
            said.append(whole(text, m))
    if said:
        # name every banned word, so fixing one doesn't just reveal the next on rerun
        quoted = ", ".join(f'"{s}"' for s in said[:4]) + (f" and {len(said) - 4} more" if len(said) > 4 else "")
        return False, f"still says {quoted}. {spec.get('why_never', '')}".strip()
    need = spec.get("need", [])
    if spec.get("line"):
        hits = [i for i in items(text) if re.search(spec["line"], i, FLAGS)]
        if not hits:
            return False, why
        if not any(all(re.search(p, i, FLAGS) for p in need) for i in hits):
            return False, spec.get("why_line", why)
        return True, ""
    if any(not re.search(p, text, FLAGS) for p in need):
        return False, why
    if "at_least" in spec:
        pattern, n = spec["at_least"]
        found = len(re.findall(pattern, text, FLAGS))
        if found < n:
            return False, f"{why} (found {found}, want {n})"
    return True, ""

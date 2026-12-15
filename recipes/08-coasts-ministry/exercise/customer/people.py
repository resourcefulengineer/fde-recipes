"""
The call. Salim (director of procurement), Maryam (head of tenders) and Talal
(information security officer) answer only what you ask.

    python3 recipes.py 08 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 08".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "08"
COMPANY = "Ministry of Coasts and Ports"
TAGLINE = "Building the shoreline."
OPENING = ("Every tender we issue, bidders send clarification questions, hundreds of them, and my "
           "officers answer each one by hand. Most have been answered before, in some old tender. I want "
           "AI drafting the answers from our archive. A contractor showed me a demo on a laptop last "
           "month. What do you need from me?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
TALAL = [
    ("Unmarked means confidential until the records officer marks it. There's a backlog of a "
     "few hundred.",
     ["unmarked"],
     lambda t: has(t, r"unmarked|no (marking|classification|label)|not marked|without (a )?(marking|classification|label)|"
                   r"missing (marking|classification)|isn.?t marked")),
    ("Newer files say PUBLIC, INTERNAL and so on in the header. Anything before 2023 was marked "
     "in Arabic: عام، داخلي، مقيد، سري. Same four levels.",
     ["arabic-markings"],
     lambda t: has(t, r"marked|marking|stamp|header|how (do you|can you) tell|how (is|are) .{0,30}(classified|labell?ed)")),
    ("Four levels: public, internal, restricted, confidential. An officer sees their own level "
     "and below. Never above, not even one sentence of it.",
     ["clearance-levels"],
     lambda t: has(t, r"clearance|classif|who (can|is allowed to|may) (see|read)|access|levels?\b|permission|need to know")),
    ("No. The drafting network is air-gapped. No internet, no cloud, not even a search query. "
     "Nothing on it talks to anything outside this building.",
     ["air-gapped"],
     lambda t: has(t, r"internet|cloud|online|offline|network|connect|\bapi\b|hosted|saas|outside|external|leave the|air.?gap")),
    ("Anything installed on that network goes through my office first. Bring me the list of "
     "every file and every library.",
     [],
     lambda t: has(t, r"install|software|librar|deploy|accredit|approv")),
    ("Talal. Information security. I say what runs here.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

MARYAM = [
    ("All the time. An addendum replaces an earlier answer. The archive keeps both, and the old "
     "one has a SUPERSEDED BY line. Quote the old one and a bidder prices on it.",
     ["superseded"],
     lambda t: has(t, r"change|addend|supersed|replac|correct|update|amend|out of date|old answers?|latest|version")),
    ("Then it goes to the committee. Never make up a figure. A bidder holds us to every number "
     "we write.",
     ["no-source"],
     lambda t: has(t, r"no (past|previous|earlier|old)|nothing (covers|in the archive)|new question|not covered|"
                   r"never (been )?asked|first time|can.?t find|isn.?t in the archive|no answer")),
    ("Half write in Arabic, half in English. Some of the archive is Arabic too. An Arabic "
     "question should find an Arabic answer.",
     ["arabic-questions"],
     lambda t: has(t, r"language|arabic|english|bilingual|عربي")),
    ("Every statement says which past document it came from. The audit bureau checks. If we "
     "can't show where a sentence came from, it doesn't go out.",
     ["cite"],
     lambda t: has(t, r"cite|citation|sources?\b|referenc|good answer|look like|audit|traceab|came from|where .{0,20}from")),
    ("Each tender has its own file: the questions, our answers, the addenda. About two thousand "
     "files since 2019. Plain text, exported from the old system.",
     [],
     lambda t: has(t, r"archive|files?\b|documents?\b|format|how many|where (are|is)|stored")),
    ("Four officers, me included. Last round, six hundred questions in three weeks.",
     [],
     lambda t: has(t, r"team|officers|staff|volume|per (week|tender)")),
    ("Talal decides that. He's the security officer.",
     [],
     lambda t: has(t, r"secur|classif|clearance|network|internet|cloud")),
    ("Hello. I've got a tender closing Thursday, so let's be quick.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

SALIM = [
    ("The clarification window is three weeks, by law. Last round we answered late and had to "
     "extend two tenders. Each extension costs a month on a project the minister has announced.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|do nothing|nothing changes|pain|what (do|would) you (want|need)")),
    ("Maryam's team uses it. Talal has to accredit anything on that network before it's switched "
     "on. Without that signature it doesn't exist.",
     ["accreditation"],
     lambda t: has(t, r"after (you|we)|maintain|owner|owns|hand ?over|who (runs|approves|signs|supports|looks after)|"
                   r"accredit|approv|sign.?off")),
    ("Answers out on time, and none we have to take back. You tell me the number.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look")),
    ("Maryam knows the archive. Talal knows the rules. Ask them.",
     [],
     lambda t: has(t, r"archive|document|classif|secur|network|language|addend")),
]

PEOPLE = {
    "salim": {"name": "Salim", "role": "director of procurement", "lines": SALIM,
              "busy": ["Ask Maryam, she runs the tenders.",
                       "I have the minister's office at noon. What do you need from me?"]},
    "maryam": {"name": "Maryam", "role": "head of tenders", "lines": MARYAM,
               "busy": ["Can you be more specific?",
                        "Which part, the archive or the answers?"],
               "nudge": ("I can tell you how answers change, what we do when nothing covers a question, "
                         "what language bidders write in, and what a good answer has to show.")},
    "talal": {"name": "Talal", "role": "information security officer", "lines": TALAL,
              "busy": ["Ask me something specific.",
                       "That's not a security question."],
              "nudge": "Ask me about the network, the classification levels, or how documents are marked."},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("salim", "While you're at it, can it score the bids too? Rank the bidders for the committee."),
    8: ("salim", "And put it on the e-tendering portal, so bidders get answers instantly. At night too."),
}

answer, main = fde_call.make(globals())

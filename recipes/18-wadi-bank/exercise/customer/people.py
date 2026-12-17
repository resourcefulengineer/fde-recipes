"""
The call. Faris (head of customer experience) and Alya (quality assurance lead) answer
only what you ask.

    python3 recipes.py 18 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 18".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "18"
COMPANY = "Wadi Bank"
TAGLINE = "Steady, since 1974. Wadi Bank."
OPENING = ("Our call centre takes four thousand calls a day. QA listens to about two percent. The "
           "recording system came with speech-to-text and a summariser. I want every call summarised "
           "and checked. Compliance said no to the vendor's version. What do you need from me?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
ALYA = [
    ("No. Calls transferred from a branch skip the IVR, so the system has no answer: consent "
     "is blank. Then the agent has to ask on the call. If they didn't ask, or the customer "
     "said no, we can't keep it. In Arabic, 'عندك مانع؟' and 'ايه' means yes, they do mind.",
     ["branch-transfers"],
     lambda t: has(t, r"branch|transfer|\bivr\b|(all|every) calls? (go|come)|skip")),
    ("The IVR asks before they reach an agent. Press 1 to agree, 2 to refuse. If they press 2, "
     "we may not keep the recording, the transcript, or a summary. Nothing.",
     ["consent"],
     lambda t: has(t, r"consent|\brecord(ed|ing)?\b|permission|agree to|opt.?out")),
    ("Out loud, as words. 'four five three two'. Sometimes in Arabic, 'اربعة خمسة'. The "
     "transcript writes whatever it heard, so the number isn't always digits.",
     ["spoken-digits"],
     lambda t: has(t, r"read (out|the|their)|spoken|out loud|aloud|say (the |their )?(card )?numbers?|as words|in words")),
    ("Card numbers. Customers read the whole sixteen digits out to verify, and the transcript "
     "keeps them. The last four are fine; QA uses them to find the call. Anything more is a "
     "PCI breach.",
     ["cards"],
     lambda t: has(t, r"card numbers?|sensitive|\bpci\b|personal data|redact|mask|what (do|must|should) (we|you) (remove|hide|strip)")),
    ("Emirates ID, for verification. Fifteen digits starting 784. Same rule as cards.",
     ["ids"],
     lambda t: has(t, r"verif|identity|emirates id|\bid\b|national id")),
    ("It's good with English words and bad with numbers. 'four' comes out as 'for', 'two' as "
     "'to', 'one' as 'won'. I've seen card numbers that are half digits, half words.",
     ["asr-errors"],
     lambda t: has(t, r"accura|speech.to.text|transcri(pt|ption|ber)s? (good|right|wrong|accurate|quality)|recogni[sz]|\basr\b|"
                   r"mistakes?|errors?|how good is")),
    ("Half are Arabic, and almost none of that is the Arabic the summariser learned. It's Gulf. "
     "'ابي الغي الكرت'. The summariser calls those general enquiries. I have a list of the "
     "common words: gulf_glossary.csv.",
     ["dialect"],
     lambda t: has(t, r"language|arabic|dialect|gulf|khaleeji|emirati|local")),
    ("Cancellations, disputes, limit increases, complaints. That's most of it.",
     [],
     lambda t: has(t, r"why do (people|customers) call|what (do|are) (people|customers|calls)|types? of calls|most calls")),
    ("Two percent of calls, picked at random. Four of us.",
     [],
     lambda t: has(t, r"how many|your team|sample|qa (team|today)|how (do|does) qa work")),
    ("No. The vendor demoed it to Faris. Compliance asked me afterwards.",
     [],
     lambda t: has(t, r"consult|asked you|involved|told you|feel about|think (of|about) (the|this)")),
    ("Hi. I'm halfway through a call review. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

FARIS = [
    ("We listen to two percent of calls. The central bank's last review found complaints we "
     "never logged because nobody heard the call. They come back in the spring.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|cost|what (do|would) you (want|need)")),
    ("Alya's team, I suppose. Or IT. Or the vendor.",
     ["owner"],
     lambda t: has(t, r"after (you|we|go.?live)|maintain|\bown|runs? (it|this)|support it|on call|hand ?over|who (looks|will|keeps)|once (we|you).{0,4}(gone|left|leave)")),
    ("The central bank is back in the spring.",
     [],
     lambda t: has(t, r"deadline|when|date|launch|weeks|spring")),
    ("Every call checked, every complaint logged. You tell me how to count it.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look")),
    ("Compliance said the vendor version keeps card numbers and calls without consent. Alya "
     "knows the detail.",
     [],
     lambda t: has(t, r"compliance|said no|why (did|was) .{0,20}(no|reject)|vendor")),
    ("Alya leads QA. Ask her anything about the calls.",
     [],
     lambda t: has(t, r"alya|qa lead|who (knows|runs)|details?")),
]

PEOPLE = {
    "faris": {"name": "Faris", "role": "head of customer experience", "lines": FARIS,
              "busy": ["Ask Alya, she listens to the calls.",
                       "I've got the board pack due. What do you need from me?"]},
    "alya": {"name": "Alya", "role": "QA lead", "lines": ALYA,
             "busy": ["Sorry, which part do you mean?",
                      "It depends on the call. Can you be more specific?"],
             "nudge": ("I know how consent works and when it doesn't, what customers read out, what the "
                       "transcripts get wrong, and what language the calls are really in. Ask me about any of that.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("faris", "While it's listening, can it score the agents' tone? Empathy, that kind of thing."),
    8: ("faris", "And a happiness score per branch, for the board. Sentiment. Simple."),
}

answer, main = fde_call.make(globals())

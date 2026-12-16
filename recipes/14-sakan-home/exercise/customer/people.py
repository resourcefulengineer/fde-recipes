"""
The call. Callum (chief digital officer) and Hana (head of content) answer only what you ask.

    python3 recipes.py 14 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 14".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "14"
COMPANY = "Sakan Home"
TAGLINE = "Home, delivered. Sakan."
OPENING = ("Forty thousand product pages, English only. We launch the Arabic site for Saudi in six "
           "weeks. We've paid for a translation engine for a year. I need you to run the pages "
           "through it and get them live. What do you need?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
HANA = [
    ("The codes. On the pilot, model SK-2240-B showed up on phones as B-2240-RL, because the "
     "Arabic runs right to left and drags the code with it. Codes and sizes have to sit in a "
     "left-to-right isolate. Our web developer explained it to me twice.",
     ["rtl-codes"],
     lambda t: has(t, r"\bcodes?\b|\bsku|model (number|code)|right.to.left|\brtl\b|bidi|display|scrambl|on (the )?phones?|mobile")),
    ("Brand names. Cloud Nine came back as 'cloud' and 'nine' in Arabic. Ours and our "
     "suppliers'. They're all in glossary.csv. Careful with Oasis, it's our house brand and "
     "also a normal word.",
     ["brands"],
     lambda t: has(t, r"brand|never (be )?translat|not (be )?translat|don'?t translat|trademark|glossary|names? of")),
    ("Exactly as on the English page. Latin digits, cm, same order. The engine turned 220 by "
     "95 into 95 by 220. A customer ordered a rug for the wrong room. We paid for the return.",
     ["units"],
     lambda t: has(t, r"size|measure|dimension|\bunits?\b|\bcm\b|numbers?|digits|weight")),
    ("Two of us. Yousef and me, around our day jobs. Sixty pages a day between us, if nothing "
     "else is on fire. The engine does two hundred a day.",
     ["reviewers"],
     lambda t: has(t, r"review|proof.?read|who (checks|reads|approves|signs)|how many (pages|people)|capacity|check (them|it|the pages) by hand")),
    ("The engine doesn't tell you. A sentence it isn't sure of comes back in English, "
     "unchanged, in the middle of the Arabic. Six percent of the pilot. Nobody noticed until "
     "a customer sent a screenshot.",
     ["passthrough"],
     lambda t: has(t, r"pilot|go(es)? wrong|went wrong|mistakes?|quality|untranslat|english (left|in)|"
                   r"how (do|would|will) (you|we) know|bad translation|errors? in")),
    ("The best sellers. The top five in any batch are most of the money. Yousef and I read "
     "every one of those before anything else.",
     ["best-sellers"],
     lambda t: has(t, r"matter most|most important|best.?sell|top (sellers|pages|products)|revenue|priorit|traffic")),
    ("Bedding and lighting are worse than sofas. Different words, more of them. The pilot was "
     "all sofas, so we thought it was fine. Check every category, not just the big one.",
     ["categories"],
     lambda t: has(t, r"categor|bedding|lighting|furniture|harder|kinds? of (product|page)|types? of (product|page)|department")),
    ("No. Callum bought the engine, then told us.",
     [],
     lambda t: has(t, r"consult|asked you|involved|told you|feel about|think (of|about) (the|this)")),
    ("Hi. I'm in the middle of the summer catalogue. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

CALLUM = [
    ("Arabic visitors convert at half the rate of English ones, and Saudi is our biggest "
     "market. Every week without Arabic is money. The launch date is in six weeks and it's "
     "in the press release.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|cost|what (do|would) you (want|need)")),
    ("Hana's team, I suppose. Or the agency that did the website. The new pages every week "
     "will need it too.",
     ["owner"],
     lambda t: has(t, r"after (you|we|go.?live)|maintain|\bown|runs? (it|this)|support it|on call|hand ?over|who (looks|will|keeps)|once (we|you).{0,4}(gone|left|leave)")),
    ("Six weeks. It's in the press release.",
     [],
     lambda t: has(t, r"deadline|when|date|launch|weeks")),
    ("All forty thousand live on launch day. That's the number I promised.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look")),
    ("Hana runs content. She'll know the details.",
     [],
     lambda t: has(t, r"hana|content team|who (knows|runs)|details?")),
]

PEOPLE = {
    "callum": {"name": "Callum", "role": "chief digital officer", "lines": CALLUM,
              "busy": ["Ask Hana, she knows the pages.",
                       "I've got a board pack to finish. What do you need from me?"]},
    "hana": {"name": "Hana", "role": "head of content", "lines": HANA,
             "busy": ["Sorry, which part do you mean?",
                      "I'd have to check. Can you ask that more specifically?"],
             "nudge": ("I know what went wrong on the pilot, what must never be translated, how "
                       "sizes and codes should look, who reviews, and which pages matter most. Ask me about any of that.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("callum", "While it's running, can it rewrite the English descriptions too? Make them more exciting."),
    8: ("callum", "And Arabic SEO keywords for every page. Generated. That's easy, right?"),
}

answer, main = fde_call.make(globals())

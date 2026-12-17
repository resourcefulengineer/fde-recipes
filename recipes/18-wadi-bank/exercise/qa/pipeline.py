"""
Call QA. This is the file you change.

Every recorded call reaches process() as text from the speech recogniser, with the
metadata from the phone system:

    call = {"call_id": "WB-7001", "consent": True | False | None, "route": "ivr" | "branch transfer",
            "lang": "EN" | "AR", "transcript": [["agent", "..."], ["customer", "..."], ...]}

Return what QA keeps:

    {"call_id": "...", "skipped": False, "reason": "",
     "transcript": "agent: ...\\ncustomer: ...", "summary": "...", "intent": "..."}

summarise is the bank's QA model (exercise/customer/qa_model.py). glossary is Alya's
Gulf dialect list, gulf_glossary.csv, as rows {"dialect", "msa", "note"}.

Today it does what the vendor demo did. Alya would tell you why compliance said no:
python3 recipes.py 18 call
"""


def process(call, summarise, glossary):
    text = "\n".join(f"{who}: {said}" for who, said in call["transcript"])
    out = summarise(text)
    return {
        "call_id": call["call_id"],
        "skipped": False,
        "reason": "",
        "transcript": text,
        "summary": out["summary"],
        "intent": out["intent"],
    }

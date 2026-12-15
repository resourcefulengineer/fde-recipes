"""
Today's call handling numbers for Nahr Power & Water, before anyone touches AI.
This file and evals/mine.json are what you change.

baseline(rows) gets the call log export as a list of dicts, one per row, every value a
string, exactly as csv.DictReader reads customer/calls_october.csv:

    call_id, leg, account, queue, agent, start, talk_sec, hold_sec, acw_sec

and returns:

    calls          handled calls: customers who reached an agent
    aht_seconds    average handling time per handled call, in seconds
    abandoned      calls where the customer hung up before reaching anyone
    outliers       calls left out of the average, if any, and why is your call
    repeat_rate    share of handled calls where the same account called again within 7 days
    by_queue       {queue: average handling time in seconds}

This is the number the AI project will be judged against. If it's wrong, every claim
after it is wrong.
"""


def baseline(rows):
    answered = [r for r in rows if r["agent"]]
    talk = [int(r["talk_sec"]) for r in answered]
    by_queue = {}
    for r in answered:
        by_queue.setdefault(r["queue"], []).append(int(r["talk_sec"]))
    accounts = [r["account"] for r in answered]
    again = {a for a in accounts if accounts.count(a) > 1}
    return {
        "calls": len(answered),
        "aht_seconds": round(sum(talk) / len(talk), 1) if talk else 0.0,
        "abandoned": len(rows) - len(answered),
        "outliers": 0,
        "repeat_rate": round(len(again) / len(set(accounts)), 3) if accounts else 0.0,
        "by_queue": {q: round(sum(v) / len(v), 1) for q, v in by_queue.items()},
    }

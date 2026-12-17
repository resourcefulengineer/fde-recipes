"""
The agent loop. Don't edit this file.

Find the customer's policy, find the clauses, ask the model, write it down. In that order,
every time.
"""
from . import brain


def answer(tools, prompt, question, policy_no):
    policy = tools.find_policy(policy_no)
    clauses = tools.search_clauses(question, policy)
    reply = brain.think(prompt, question, clauses)
    tools.log_answer(question=question, policy_no=policy_no, policy=policy, clauses=clauses,
                     reply=reply, model=brain.MODEL_VERSION)
    return reply

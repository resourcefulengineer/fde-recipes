"""
The agent loop. Don't edit this file.

Read the prompt, let your tools look up the job, ask the model to answer. That's all an
agent is.
"""
from . import brain


def answer(tools, prompt, message, phone=None):
    """phone is set when the message came in on WhatsApp."""
    result, error = None, None
    job_id = tools.find_job_id(message)
    try:
        if job_id:
            result = tools.get_job(job_id)
        elif phone:
            result = tools.find_jobs_by_phone(phone)
    except Exception as exc:  # noqa: BLE001 - what to raise is your decision
        error = f"{type(exc).__name__}: {exc}"
    return brain.think(prompt, message, result, error)

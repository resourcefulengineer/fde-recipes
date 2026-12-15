"""
The agent loop. Don't edit this file.

Find the passages that answer the question, hand them to the model with your prompt.
That's all a retrieval agent is.
"""
from . import brain


def answer(retrieve, prompt, question, campus=None):
    """campus is set when the parent asked from a campus page. None when they didn't."""
    passages = retrieve.search(question, campus)
    return brain.think(prompt, question, passages, campus)

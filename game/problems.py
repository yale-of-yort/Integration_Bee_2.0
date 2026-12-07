"""Loads the integral dataset and deals problems out for a match.

A problem is a dict like this (see data/integrals.json):
    {
      "id": "ibp-01",
      "topic": "integration by parts",
      "difficulty": 1,                       # 1 = warm-up, 2 = standard, 3 = hard
      "prompt": "Evaluate the integral.",    # shown above the math on the web page
      "latex": "\\int_{0}^{\\pi} x\\sin x\\,dx",   # the math, for the web page ("" for word problems)
      "text": "integral from 0 to pi of x*sin(x) dx",  # plain version for the terminal
      "answer": "pi",                        # an exact answer the checker can read
      "answer_latex": "\\pi",                # pretty answer, shown after the round
      "value": 3.141592653589793             # the number the checker compares against
    }
"""

import json
import random
from pathlib import Path

# data/integrals.json, found relative to this file so it works from any folder.
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "integrals.json"

REQUIRED_KEYS = ("id", "topic", "difficulty", "prompt", "latex", "text",
                 "answer", "answer_latex", "value")


def load_problems(path=DATA_FILE):
    """Read the JSON file and return the list of problem dicts.

    Raises ValueError if a problem is missing a key or two problems share an id.
    """
    with open(path, encoding="utf-8") as file:
        problems = json.load(file)

    seen_ids = set()
    for problem in problems:
        for key in REQUIRED_KEYS:
            if key not in problem:
                raise ValueError(f"Problem {problem.get('id')} is missing '{key}'")
        if problem["id"] in seen_ids:
            raise ValueError(f"Two problems have the id {problem['id']}")
        seen_ids.add(problem["id"])

    return problems


def filter_problems(problems, topics=None, max_difficulty=None):
    """Return a new list with only the problems that match.

    topics:          None means any topic; otherwise a list like ["arc length"]
    max_difficulty:  None means any; otherwise keep difficulty <= max_difficulty
    """
    kept = []
    for problem in problems:
        if topics is not None and problem["topic"] not in topics:
            continue
        if max_difficulty is not None and problem["difficulty"] > max_difficulty:
            continue
        kept.append(problem)
    return kept


def make_deck(problems, seed=None):
    """Return a shuffled copy of the problems. The original list is not changed.

    The same seed always gives the same order, which keeps tests repeatable.
    """
    deck = list(problems)  # list(...) makes a copy
    random.Random(seed).shuffle(deck)
    return deck

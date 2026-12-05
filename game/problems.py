"""Loads the integral dataset and deals problems out for a match.

YOU WRITE THIS FILE. Spec: tests/test_problems.py
Run:  pytest tests/test_problems.py -x

A problem is a dict like this (see data/integrals.json):
    {
      "id": "ibp-01",
      "topic": "integration by parts",
      "difficulty": 1,                       # 1 = warm-up, 2 = standard, 3 = hard
      "prompt": "Evaluate the integral.",    # shown above the math (web, Phase 3)
      "latex": "\\int_{0}^{\\pi} x\\sin x\\,dx",   # math for the web page ("" for word problems)
      "text": "integral from 0 to pi of x*sin(x) dx",  # plain version for the terminal
      "answer": "pi",                        # an exact answer the checker can read
      "answer_latex": "\\pi",                # pretty answer, shown after the round
      "value": 3.141592653589793             # the number the checker compares against
    }
"""

import json
import random
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "integrals.json"

REQUIRED_KEYS = ("id", "topic", "difficulty", "prompt", "latex", "text",
                 "answer", "answer_latex", "value")


def load_problems(path=DATA_FILE):
    """Read the JSON file at `path` and return the list of problem dicts.

    Raise ValueError if any problem is missing one of REQUIRED_KEYS
    (say which id/key in the message) or if two problems share an id.
    Open the file with encoding="utf-8".
    """
    # TODO
    raise NotImplementedError


def filter_problems(problems, topics=None, max_difficulty=None):
    """Return a NEW list with only the problems that match.

    topics:          None means any topic; otherwise a list like ["arc length"]
    max_difficulty:  None means any; otherwise keep difficulty <= max_difficulty
    The original list must not change.
    """
    # TODO
    raise NotImplementedError


def make_deck(problems, seed=None):
    """Return a shuffled COPY of `problems` (the original list keeps its order).

    Use random.Random(seed) so that the same seed always gives the same order.
    That makes the tests repeatable, and later lets two players see the same
    problems in the same order.
    """
    # TODO
    raise NotImplementedError

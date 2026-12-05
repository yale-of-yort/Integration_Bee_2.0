"""Checks the dataset itself, using YOUR checker.

Once your evaluate() works, every stored answer must evaluate to its stored
value. If you add integrals later, these tests catch typos in them.
"""
import json

import pytest

from game.checker import CORRECT, check_answer, evaluate
from game.problems import DATA_FILE

# Read the file directly (not with your load_problems) so this file still
# works while problems.py is unfinished.
PROBLEMS = json.loads(DATA_FILE.read_text(encoding="utf-8"))


@pytest.mark.parametrize("p", PROBLEMS, ids=lambda p: p["id"])
def test_answer_matches_value(p):
    assert evaluate(p["answer"]) == pytest.approx(p["value"], rel=1e-12)
    assert check_answer(p["answer"], p["value"]) == CORRECT


def test_difficulties_are_1_to_3():
    assert {p["difficulty"] for p in PROBLEMS} <= {1, 2, 3}


def test_every_problem_has_something_to_show():
    for p in PROBLEMS:
        assert p["latex"] or p["prompt"] != "Evaluate the integral.", p["id"]
        assert p["text"], p["id"]

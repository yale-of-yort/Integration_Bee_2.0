"""BONUS goals for the checker. Not run by plain `pytest`.

Run them on purpose once the main tests pass:
    pytest tests/stretch/checker_stretch.py

People type math the way they write it: 2pi, 3sqrt(2), (1+e)(1-e), and on
phones the symbol π. Python's parser rejects all of these, so normalize()
needs to insert the missing "*" first. Hint: walk through the text one
character at a time and decide whether a "*" belongs between the previous
character and this one. Careful: the "e" inside "sec" is not the constant e.
"""
import math

import pytest

from game.checker import evaluate


@pytest.mark.parametrize("text, expected", [
    ("2pi", 2 * math.pi),
    ("3sqrt(2)", 3 * math.sqrt(2)),
    ("2(3)", 6),
    ("(1+e)(1-e)", (1 + math.e) * (1 - math.e)),
    ("(2)pi", 2 * math.pi),
    ("pi(2)", 2 * math.pi),
    ("2e", 2 * math.e),
    ("4pi^2", 4 * math.pi ** 2),
    ("sec(0)", 1),
    ("π/4", math.pi / 4),
    ("2π", 2 * math.pi),
])
def test_implicit_multiplication_and_pi_symbol(text, expected):
    assert evaluate(text) == pytest.approx(expected)

"""Spec for game/checker.py. Ordered easy -> hard: make them pass top to bottom.

pytest.approx(x) means "equal to x, allowing for tiny float rounding".
pytest.raises(E) means "the code inside must raise E".
"""
import math
import time

import pytest

from game.checker import (CORRECT, INCORRECT, INVALID, InvalidAnswer,
                          check_answer, evaluate, normalize)


# ---------- normalize ----------
def test_normalize_strips_and_lowercases():
    assert normalize("  PI/4  ") == "pi/4"


def test_normalize_turns_caret_into_power():
    assert normalize("e^2") == "e**2"
    assert normalize("pi^2/4 - 2") == "pi**2/4 - 2"


# ---------- evaluate: numbers and arithmetic ----------
def test_whole_number():
    assert evaluate("7") == 7.0


def test_result_is_a_float():
    assert isinstance(evaluate("7"), float)


def test_arithmetic():
    assert evaluate("1 + 2 * 3") == pytest.approx(7)
    assert evaluate("(1 + 2) * 3") == pytest.approx(9)
    assert evaluate("2/15") == pytest.approx(2 / 15)
    assert evaluate("2^3") == pytest.approx(8)
    assert evaluate("2**3") == pytest.approx(8)


def test_negative_and_plus_sign():
    assert evaluate("-1/4") == pytest.approx(-0.25)
    assert evaluate("+5") == pytest.approx(5)
    assert evaluate("-(2 - 5)") == pytest.approx(3)


# ---------- evaluate: constants and functions ----------
def test_constants():
    assert evaluate("pi") == pytest.approx(math.pi)
    assert evaluate("e") == pytest.approx(math.e)
    assert evaluate("PI") == pytest.approx(math.pi)


def test_functions():
    assert evaluate("sqrt(9)") == pytest.approx(3)
    assert evaluate("ln(e)") == pytest.approx(1)
    assert evaluate("log(e^2)") == pytest.approx(2)  # log means natural log
    assert evaluate("exp(1)") == pytest.approx(math.e)
    assert evaluate("sin(pi/2)") == pytest.approx(1)
    assert evaluate("cos(0)") == pytest.approx(1)
    assert evaluate("tan(pi/4)") == pytest.approx(1)
    assert evaluate("sec(0)") == pytest.approx(1)
    assert evaluate("csc(pi/2)") == pytest.approx(1)
    assert evaluate("cot(pi/4)") == pytest.approx(1)


def test_inverse_trig_both_spellings():
    assert evaluate("atan(1)") == pytest.approx(math.pi / 4)
    assert evaluate("arctan(1)") == pytest.approx(math.pi / 4)
    assert evaluate("asin(1)") == pytest.approx(math.pi / 2)
    assert evaluate("arcsin(1)") == pytest.approx(math.pi / 2)
    assert evaluate("acos(0)") == pytest.approx(math.pi / 2)
    assert evaluate("arccos(0)") == pytest.approx(math.pi / 2)


def test_real_answers_from_the_dataset():
    assert evaluate("pi/4 - ln(2)/2") == pytest.approx(math.pi / 4 - math.log(2) / 2)
    assert evaluate("(e^pi + 1)/2") == pytest.approx((math.exp(math.pi) + 1) / 2)
    assert evaluate("sqrt(3) + ln(2 + sqrt(3))/2") == pytest.approx(
        math.sqrt(3) + math.log(2 + math.sqrt(3)) / 2)
    assert evaluate("pi*(10*sqrt(10) - 1)/27") == pytest.approx(
        math.pi * (10 * math.sqrt(10) - 1) / 27)


# ---------- evaluate: things that must be rejected ----------
@pytest.mark.parametrize("text", [
    "",                 # nothing typed
    "   ",              # only spaces
    "pi/",              # bad syntax
    "x",                # unknown name
    "x(2)",             # unknown function
    "sqrt",             # a function name without calling it
    "sqrt(1, 2)",       # too many arguments
    "sqrt()",           # too few arguments
    "sqrt(x=4)",        # keyword argument
    "'pi'",             # a string, not a number
    "[1, 2]",           # a list
    "1 < 2",            # a comparison
    "True",             # a boolean
    "1 if 1 else 2",    # an if-expression
    "pi.real",          # attribute access
    "lambda: 1",        # a function definition
])
def test_rejects_things_that_are_not_math(text):
    with pytest.raises(InvalidAnswer):
        evaluate(text)


def test_rejects_decimals():
    # Answers must be exact: 0.785 is not pi/4.
    with pytest.raises(InvalidAnswer):
        evaluate("0.5")
    with pytest.raises(InvalidAnswer):
        evaluate("3.14159")


def test_rejects_math_errors():
    for text in ["1/0", "ln(0)", "sqrt(-1)", "ln(-1)"]:
        with pytest.raises(InvalidAnswer):
            evaluate(text)


def test_rejects_text_that_is_too_long():
    with pytest.raises(InvalidAnswer):
        evaluate("1+" * 60 + "1")


def test_blocks_code_injection():
    # The whole reason we don't use eval(). None of these may run.
    for text in ["__import__('os').system('echo hacked')",
                 "open('secrets.txt')",
                 "().__class__.__bases__"]:
        with pytest.raises(InvalidAnswer):
            evaluate(text)


def test_huge_powers_fail_fast_instead_of_freezing():
    start = time.perf_counter()
    with pytest.raises(InvalidAnswer):
        evaluate("9^9^9^9")
    assert time.perf_counter() - start < 1.0


def test_error_message_is_friendly():
    with pytest.raises(InvalidAnswer) as info:
        evaluate("x")
    assert str(info.value) != ""


# ---------- check_answer ----------
def test_check_answer_correct():
    assert check_answer("pi/4", math.pi / 4) == CORRECT


def test_check_answer_accepts_equivalent_forms():
    expected = 2 / 15
    for text in ["2/15", "4/30", "(1/3) - (1/5)", "2 / 15"]:
        assert check_answer(text, expected) == CORRECT


def test_check_answer_incorrect():
    assert check_answer("pi/2", math.pi / 4) == INCORRECT


def test_check_answer_close_but_wrong_is_incorrect():
    assert check_answer("22/7", math.pi) == INCORRECT


def test_check_answer_invalid():
    assert check_answer("pi/", math.pi) == INVALID
    assert check_answer("0.785398", math.pi / 4) == INVALID


def test_check_answer_never_crashes():
    for text in ["", "))))", "9^9^9^9", "ln(0)", "__import__('os')"]:
        assert check_answer(text, 1.0) == INVALID

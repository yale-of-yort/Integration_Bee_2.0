"""Answer checker: turns what a player typed into a number and grades it.

YOU WRITE THIS FILE. The tests in tests/test_checker.py describe exactly what
each function must do. They are ordered easy -> hard, so make them pass one
at a time:   pytest tests/test_checker.py -x   (-x stops at the first failure)

Why not just use eval()?
    eval("pi/4") works, but eval() runs ANY Python. On a public website a player
    could type  __import__('os').system('...')  and run code on your server.
    So we parse the text into a tree with the `ast` module and only allow the
    node types we trust (numbers, + - * / **, a few math functions, pi and e).

Answers the checker must understand (see the tests for the full list):
    pi/4 - ln(2)/2      2*e - 4      (e^pi + 1)/2      sqrt(3)/3      -1/4
"""

import ast
import math

# --- Results returned by check_answer(). Use these names, never the raw strings.
CORRECT = "correct"
INCORRECT = "incorrect"
INVALID = "invalid"

MAX_LENGTH = 100  # longer input is rejected before parsing

# --- Names a player may use.
# TODO: fill these two dictionaries in.
#   CONSTANTS maps a name to a number, e.g. "pi" -> math.pi
#   FUNCTIONS maps a name to a one-argument function, e.g. "sqrt" -> math.sqrt
#   The tests expect: pi, e  and  sqrt, ln, log, exp, sin, cos, tan, sec, csc,
#   cot, asin, acos, atan, arcsin, arccos, arctan.
#   ln and log both mean the natural log. sec/csc/cot are not in `math`;
#   a lambda works:  "sec": lambda x: 1 / math.cos(x)
CONSTANTS = {}
FUNCTIONS = {}


class InvalidAnswer(ValueError):
    """Raised when the text can't be read as an exact math answer.

    The message should be friendly enough to show the player,
    e.g. "Unknown name: x" or "Use exact values, not decimals".
    """


def normalize(text):
    """Clean up raw input before parsing.

    - strip spaces from both ends
    - lowercase it  ("PI/4" -> "pi/4")
    - turn the caret into Python's power operator  ("e^2" -> "e**2")
    """
    # TODO
    raise NotImplementedError


def evaluate(text):
    """Return the value of a math expression as a float.

    Raise InvalidAnswer if the text is empty, longer than MAX_LENGTH, not valid
    syntax, uses anything that is not allowed, contains a decimal point, or
    can't be computed (ln(0), 1/0, sqrt(-1), a number too big for a float...).

    Hints:
      tree = ast.parse(normalize(text), mode="eval")   # SyntaxError if bad syntax
      Then write a helper  _eval_node(node)  that looks at type(node) and handles:
        ast.Expression  -> evaluate node.body
        ast.Constant    -> ints only (bool is a subclass of int: reject it). Return float(value)
        ast.Name        -> look up CONSTANTS
        ast.UnaryOp     -> ast.USub (minus sign) and ast.UAdd
        ast.BinOp       -> ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow
        ast.Call        -> a Name in FUNCTIONS with exactly one argument, no keywords
        anything else   -> raise InvalidAnswer
      It calls itself on the child nodes (recursion!).
      Work with floats everywhere: 9.0 ** 9.0 ** 9.0 fails fast with
      OverflowError, while the int version would freeze your server.
      Try  print(ast.dump(ast.parse("pi/4 - ln(2)", mode="eval"), indent=2))
      in a Python shell to see what a tree looks like.
    """
    # TODO
    raise NotImplementedError


def check_answer(text, expected):
    """Grade an answer against the expected value (a float from the dataset).

    Return CORRECT if evaluate(text) is within a tiny tolerance of expected,
    INCORRECT if it's a valid number that is wrong, and INVALID if evaluate()
    raised InvalidAnswer. Floats are never compared with == here: use
    math.isclose(value, expected, rel_tol=1e-9, abs_tol=1e-12).
    """
    # TODO
    raise NotImplementedError

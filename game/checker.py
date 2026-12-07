"""Answer checker: turns what a player typed into a number and grades it.

Why not just use eval()?
    eval("pi/4") works, but eval() runs ANY Python. On a public website a player
    could type  __import__('os').system('...')  and run code on our server.
    So we let Python's `ast` module turn the text into a tree, then walk the
    tree ourselves and only allow the few things we trust: whole numbers,
    + - * / **, pi, e, and the math functions listed below.

Answers the checker understands, for example:
    pi/4 - ln(2)/2      2*e - 4      (e^pi + 1)/2      sqrt(3)/3      -1/4
"""

import ast
import math

# The three results check_answer() can give back.
CORRECT = "correct"
INCORRECT = "incorrect"
INVALID = "invalid"

MAX_LENGTH = 100  # longer input is rejected before we even look at it

# Names a player may type that stand for a number.
CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}

# Names a player may type that are functions of one number.
# ln and log both mean the natural log.
FUNCTIONS = {
    "sqrt": math.sqrt,
    "ln": math.log,
    "log": math.log,
    "exp": math.exp,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "sec": lambda x: 1 / math.cos(x),
    "csc": lambda x: 1 / math.sin(x),
    "cot": lambda x: 1 / math.tan(x),
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "arcsin": math.asin,
    "arccos": math.acos,
    "arctan": math.atan,
}


class InvalidAnswer(ValueError):
    """Raised when the text can't be read as an exact math answer.

    The message is shown to the player, so it should be friendly.
    """


def normalize(text):
    """Clean up raw input before parsing.

    - strip spaces from both ends
    - lowercase it  ("PI/4" -> "pi/4")
    - turn the caret into Python's power operator  ("e^2" -> "e**2")
    """
    new_text = text.strip()
    new_text = new_text.lower()
    new_text = new_text.replace("^", "**")
    return new_text


def _eval_node(node):
    """Work out the value of one piece of the tree.

    Each `if` handles one kind of piece. Pieces that contain other pieces
    (like 2 + 3) call _eval_node again on their parts: that is recursion.
    Anything we didn't plan for reaches the last line and is rejected.
    """
    # The wrapper around the whole expression.
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)

    # A number someone typed, like 7.
    if isinstance(node, ast.Constant):
        value = node.value
        # True/False count as numbers in Python, so reject them first.
        if isinstance(value, bool):
            raise InvalidAnswer("Only numbers are allowed")
        if isinstance(value, float):
            raise InvalidAnswer("Use exact values, not decimals")
        if not isinstance(value, int):
            raise InvalidAnswer("Only numbers are allowed")
        return float(value)

    # A name, like pi or e.
    if isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
        raise InvalidAnswer(f"Unknown name: {node.id}")

    # A sign in front of something: -5 or +5.
    if isinstance(node, ast.UnaryOp):
        value = _eval_node(node.operand)
        if isinstance(node.op, ast.USub):
            return -value
        if isinstance(node.op, ast.UAdd):
            return value

    # Two things joined by an operator: left op right.
    if isinstance(node, ast.BinOp):
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
        if isinstance(node.op, ast.Pow):
            return left ** right

    # A function call, like sqrt(3). Must be one of OUR functions,
    # with exactly one input and no "name=value" inputs.
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
            raise InvalidAnswer("Unknown function")
        if len(node.args) != 1 or node.keywords:
            raise InvalidAnswer("Functions take exactly one input")
        function = FUNCTIONS[node.func.id]
        return function(_eval_node(node.args[0]))

    # Anything else (strings, lists, comparisons, ...) is not allowed.
    raise InvalidAnswer("That isn't a math expression")


def evaluate(text):
    """Return the value of a math expression as a float.

    Raises InvalidAnswer if the text can't be used as an answer.
    """
    if text.strip() == "":
        raise InvalidAnswer("Type an answer first")
    if len(text) > MAX_LENGTH:
        raise InvalidAnswer("That answer is too long")

    # Step 1: turn the text into a tree. Bad syntax like "pi/" fails here.
    try:
        tree = ast.parse(normalize(text), mode="eval")
    except SyntaxError:
        raise InvalidAnswer("Couldn't read that, check your brackets and operators")

    # Step 2: work out the tree's value.
    try:
        value = _eval_node(tree)
    except InvalidAnswer:
        raise  # already has a friendly message, pass it on unchanged
    except (ZeroDivisionError, ValueError, OverflowError):
        # 1/0, ln(0), sqrt(-1), 9^9^9^9 ...
        raise InvalidAnswer("That can't be computed")

    # A negative number to a fractional power gives a complex number in Python.
    if isinstance(value, complex) or not math.isfinite(value):
        raise InvalidAnswer("That can't be computed")
    return value


def check_answer(text, expected):
    """Grade an answer against the expected value (a float from the dataset).

    Returns CORRECT, INCORRECT or INVALID.
    Floats are compared with math.isclose, never ==, because of rounding.
    """
    try:
        value = evaluate(text)
    except InvalidAnswer:
        return INVALID
    if math.isclose(value, expected, rel_tol=1e-9, abs_tol=1e-12):
        return CORRECT
    return INCORRECT

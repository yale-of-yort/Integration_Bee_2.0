import ast
import math

CORRECT = "correct"
INCORRECT = "incorrect"
INVALID = "invalid"

MAX_LENGTH = 100

CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}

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
    pass


def normalize(text):
    new_text = text.strip()
    new_text = new_text.lower()
    new_text = new_text.replace("^", "**")
    return new_text


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)

    if isinstance(node, ast.Constant):
        value = node.value
        # True/False count as numbers in Python, so reject them first
        if isinstance(value, bool):
            raise InvalidAnswer("Only numbers are allowed")
        if isinstance(value, float):
            raise InvalidAnswer("Use exact values, not decimals")
        if not isinstance(value, int):
            raise InvalidAnswer("Only numbers are allowed")
        return float(value)

    if isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
        raise InvalidAnswer(f"Unknown name: {node.id}")

    if isinstance(node, ast.UnaryOp):
        value = _eval_node(node.operand)
        if isinstance(node.op, ast.USub):
            return -value
        if isinstance(node.op, ast.UAdd):
            return value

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

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
            raise InvalidAnswer("Unknown function")
        if len(node.args) != 1 or node.keywords:
            raise InvalidAnswer("Functions take exactly one input")
        function = FUNCTIONS[node.func.id]
        return function(_eval_node(node.args[0]))

    raise InvalidAnswer("That isn't a math expression")


def evaluate(text):
    if text.strip() == "":
        raise InvalidAnswer("Type an answer first")
    if len(text) > MAX_LENGTH:
        raise InvalidAnswer("That answer is too long")

    try:
        tree = ast.parse(normalize(text), mode="eval")
    except SyntaxError:
        raise InvalidAnswer("Couldn't read that, check your brackets and operators")

    try:
        value = _eval_node(tree)
    except InvalidAnswer:
        raise
    except (ZeroDivisionError, ValueError, OverflowError):
        raise InvalidAnswer("That can't be computed")

    # a negative number to a fractional power gives a complex number
    if isinstance(value, complex) or not math.isfinite(value):
        raise InvalidAnswer("That can't be computed")
    return value


def check_answer(text, expected):
    try:
        value = evaluate(text)
    except InvalidAnswer:
        return INVALID
    if math.isclose(value, expected, rel_tol=1e-9, abs_tol=1e-12):
        return CORRECT
    return INCORRECT

import json
import random
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "integrals.json"

REQUIRED_KEYS = ("id", "topic", "difficulty", "prompt", "latex", "text",
                 "answer", "answer_latex", "value")


def load_problems(path=DATA_FILE):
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
    kept = []
    for problem in problems:
        if topics is not None and problem["topic"] not in topics:
            continue
        if max_difficulty is not None and problem["difficulty"] > max_difficulty:
            continue
        kept.append(problem)
    return kept


def make_deck(problems, seed=None):
    deck = list(problems)  # copy, so the original list is not shuffled
    random.Random(seed).shuffle(deck)
    return deck

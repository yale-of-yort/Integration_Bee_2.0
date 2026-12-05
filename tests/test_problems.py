"""Spec for game/problems.py.

tmp_path is a pytest feature: a fresh empty folder for each test, so tests
can write throwaway files without touching the real dataset.
"""
import json

import pytest

from game.problems import (REQUIRED_KEYS, filter_problems, load_problems,
                           make_deck)


def make_problem(id, topic="arc length", difficulty=1):
    return {"id": id, "topic": topic, "difficulty": difficulty,
            "prompt": "Evaluate the integral.", "latex": "", "text": "...",
            "answer": "1", "answer_latex": "1", "value": 1.0}


def write_json(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


# ---------- load_problems ----------
def test_loads_the_real_dataset():
    problems = load_problems()
    assert isinstance(problems, list)
    assert len(problems) >= 50
    assert all(isinstance(p, dict) for p in problems)


def test_loads_a_file_you_point_it_at(tmp_path):
    path = write_json(tmp_path / "mini.json", [make_problem("a"), make_problem("b")])
    problems = load_problems(path)
    assert [p["id"] for p in problems] == ["a", "b"]


def test_missing_key_is_an_error(tmp_path):
    broken = make_problem("a")
    del broken["value"]
    path = write_json(tmp_path / "broken.json", [broken])
    with pytest.raises(ValueError):
        load_problems(path)


def test_duplicate_ids_are_an_error(tmp_path):
    path = write_json(tmp_path / "dupes.json", [make_problem("a"), make_problem("a")])
    with pytest.raises(ValueError):
        load_problems(path)


# ---------- filter_problems ----------
PROBLEMS = [
    make_problem("a", "arc length", 1),
    make_problem("b", "arc length", 3),
    make_problem("c", "partial fractions", 2),
    make_problem("d", "improper integrals", 1),
]


def ids(problems):
    return [p["id"] for p in problems]


def test_filter_with_no_options_keeps_everything():
    assert ids(filter_problems(PROBLEMS)) == ["a", "b", "c", "d"]


def test_filter_by_topic():
    assert ids(filter_problems(PROBLEMS, topics=["arc length"])) == ["a", "b"]
    assert ids(filter_problems(PROBLEMS, topics=["arc length", "improper integrals"])) == ["a", "b", "d"]


def test_filter_by_difficulty():
    assert ids(filter_problems(PROBLEMS, max_difficulty=1)) == ["a", "d"]
    assert ids(filter_problems(PROBLEMS, max_difficulty=2)) == ["a", "c", "d"]


def test_filter_by_both():
    assert ids(filter_problems(PROBLEMS, topics=["arc length"], max_difficulty=2)) == ["a"]


def test_filter_returns_a_new_list():
    before = list(PROBLEMS)
    result = filter_problems(PROBLEMS, max_difficulty=1)
    assert result is not PROBLEMS
    assert PROBLEMS == before


# ---------- make_deck ----------
def test_deck_has_the_same_problems():
    deck = make_deck(PROBLEMS, seed=1)
    assert sorted(ids(deck)) == ["a", "b", "c", "d"]


def test_deck_does_not_change_the_original():
    before = ids(PROBLEMS)
    make_deck(PROBLEMS, seed=1)
    assert ids(PROBLEMS) == before


def test_same_seed_same_order():
    problems = load_problems()
    assert ids(make_deck(problems, seed=42)) == ids(make_deck(problems, seed=42))


def test_different_seeds_usually_differ():
    problems = load_problems()
    orders = {tuple(ids(make_deck(problems, seed=s))) for s in range(5)}
    assert len(orders) > 1

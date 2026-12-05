"""Spec for game/match.py."""
import math

import pytest

from game.checker import CORRECT, INCORRECT, INVALID
from game.match import MATCH_OVER, Match


def problem(id, answer, value):
    return {"id": id, "topic": "t", "difficulty": 1, "prompt": "", "latex": "",
            "text": "", "answer": answer, "answer_latex": "", "value": value}


# Answers are 1, 2, 3, ... so tests can type them easily.
DECK = [problem(f"p{n}", str(n), float(n)) for n in range(1, 20)]


def new_match(target=3):
    return Match(["ana", "ben"], target, list(DECK))


# ---------- setup ----------
def test_starting_state():
    m = new_match()
    assert m.scores == {"ana": 0, "ben": 0}
    assert m.round_number == 1
    assert m.winner is None
    assert not m.is_over()
    assert m.current_problem()["id"] == "p1"


@pytest.mark.parametrize("players", [
    ["ana"],                  # only one player
    ["ana", "ben", "cy"],     # three players
    ["ana", "ana"],           # same name twice
    ["ana", ""],              # empty name
])
def test_needs_two_different_players(players):
    with pytest.raises(ValueError):
        Match(players, 3, list(DECK))


@pytest.mark.parametrize("target", [0, -1, 11, 2.5, "3"])
def test_bad_target_score(target):
    with pytest.raises(ValueError):
        Match(["ana", "ben"], target, list(DECK))


def test_any_target_from_1_to_10_is_fine():
    for target in range(1, 11):
        Match(["ana", "ben"], target, list(DECK))


def test_needs_enough_problems_for_the_longest_match():
    # First to 3: the longest match is 3-2, which is 5 rounds.
    Match(["ana", "ben"], 3, DECK[:5])  # just enough
    with pytest.raises(ValueError):
        Match(["ana", "ben"], 3, DECK[:4])


# ---------- answering ----------
def test_correct_answer_scores_and_moves_on():
    m = new_match()
    assert m.submit("ana", "1") == CORRECT
    assert m.scores == {"ana": 1, "ben": 0}
    assert m.round_number == 2
    assert m.current_problem()["id"] == "p2"


def test_wrong_answer_changes_nothing():
    m = new_match()
    assert m.submit("ben", "7") == INCORRECT
    assert m.scores == {"ana": 0, "ben": 0}
    assert m.round_number == 1
    assert m.current_problem()["id"] == "p1"


def test_unreadable_answer_is_invalid_and_changes_nothing():
    m = new_match()
    assert m.submit("ben", "1/") == INVALID
    assert m.scores == {"ana": 0, "ben": 0}
    assert m.round_number == 1


def test_equivalent_form_counts():
    m = Match(["ana", "ben"], 1, [problem("q", "pi/4", math.pi / 4)])
    assert m.submit("ben", "atan(1)") == CORRECT


def test_unknown_player():
    m = new_match()
    with pytest.raises(ValueError):
        m.submit("zed", "1")


# ---------- winning ----------
def test_first_to_target_wins():
    m = new_match(target=3)
    m.submit("ana", "1")   # 1-0
    m.submit("ben", "2")   # 1-1
    m.submit("ana", "3")   # 2-1
    assert not m.is_over()
    m.submit("ana", "4")   # 3-1, ana wins
    assert m.is_over()
    assert m.winner == "ana"
    assert m.scores == {"ana": 3, "ben": 1}


def test_nothing_counts_after_the_match_ends():
    m = new_match(target=1)
    m.submit("ben", "1")
    assert m.winner == "ben"
    assert m.current_problem() is None
    assert m.submit("ana", "2") == MATCH_OVER
    assert m.scores == {"ana": 0, "ben": 1}


def test_longest_possible_match_uses_every_problem():
    m = Match(["ana", "ben"], 3, DECK[:5])
    for n, player in enumerate(["ana", "ben", "ana", "ben", "ana"], start=1):
        assert m.submit(player, str(n)) == CORRECT
    assert m.winner == "ana"
    assert m.scores == {"ana": 3, "ben": 2}

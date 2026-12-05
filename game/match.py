"""The rules of one match: two players race, first to `target_score` wins.

YOU WRITE THIS FILE. Spec: tests/test_match.py
Run:  pytest tests/test_match.py -x

This class knows nothing about terminals or websites. Phase 1's terminal game
and Phase 2's web server both use it unchanged. Keeping the rules separate
from the screen is the most important design idea in the project.

How a match flows:
    match = Match(["ana", "ben"], target_score=3, problems=deck)
    match.current_problem()          -> problem dict for round 1
    match.submit("ben", "pi/2")      -> "incorrect"   (nothing changes)
    match.submit("ana", "pi")        -> "correct"     (ana +1, round 2 starts)
    ...
    match.is_over()  -> True once someone reaches target_score
    match.winner     -> "ana"
"""

from game.checker import CORRECT, check_answer

MIN_TARGET = 1
MAX_TARGET = 10
MATCH_OVER = "match_over"  # submit() returns this once the match has ended


class Match:
    def __init__(self, players, target_score, problems):
        """Set up a match.

        Raise ValueError when:
          - players is not exactly 2 names, a name is empty, or both names are the same
          - target_score is not an int from MIN_TARGET to MAX_TARGET
          - there are fewer problems than the longest possible match needs
            (think: with first-to-3, how many rounds can a match last at most?)

        Attributes the tests read:
          self.players       the two names
          self.target_score
          self.scores        dict: name -> points, both starting at 0
          self.round_number  starts at 1
          self.winner        None until someone wins
        """
        # TODO
        raise NotImplementedError

    def current_problem(self):
        """Return the problem being raced right now, or None if the match is over."""
        # TODO
        raise NotImplementedError

    def is_over(self):
        """True once a player has reached target_score."""
        # TODO
        raise NotImplementedError

    def submit(self, player, answer_text):
        """A player sends an answer for the current problem.

        - unknown player         -> raise ValueError
        - match already over     -> return MATCH_OVER
        - otherwise grade it with check_answer(answer_text, problem["value"])
          and return the result (CORRECT / INCORRECT / INVALID).
          On CORRECT: give that player a point. If that makes them reach
          target_score, set self.winner. If not, move on to the next problem
          and add 1 to round_number.
        """
        # TODO
        raise NotImplementedError

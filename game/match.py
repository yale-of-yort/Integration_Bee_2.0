"""The rules of one match: two players race, first to `target_score` wins.

This class knows nothing about terminals or websites. The terminal game and
the web server both use it unchanged. Keeping the rules separate from the
screen is the most important design idea in the project.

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
        # Exactly two players, both with a name, and not the same name.
        if len(players) != 2:
            raise ValueError("A match needs exactly 2 players")
        if players[0] == "" or players[1] == "":
            raise ValueError("Players need names")
        if players[0] == players[1]:
            raise ValueError("Players need different names")

        # target_score must be a whole number from 1 to 10.
        # (bool is checked because Python treats True as the int 1.)
        if isinstance(target_score, bool) or not isinstance(target_score, int):
            raise ValueError("The target score must be a whole number")
        if target_score < MIN_TARGET or target_score > MAX_TARGET:
            raise ValueError(f"The target score must be {MIN_TARGET} to {MAX_TARGET}")

        # Longest possible match: both players reach target - 1,
        # then one more round decides it. First to 3 -> at most 5 rounds.
        longest_match = 2 * target_score - 1
        if len(problems) < longest_match:
            raise ValueError("Not enough problems for this match")

        self.players = list(players)
        self.target_score = target_score
        self.problems = list(problems)
        self.scores = {players[0]: 0, players[1]: 0}
        self.round_number = 1
        self.winner = None

    def current_problem(self):
        """The problem being raced right now, or None if the match is over."""
        if self.is_over():
            return None
        # round 1 uses problems[0], round 2 uses problems[1], ...
        return self.problems[self.round_number - 1]

    def is_over(self):
        return self.winner is not None

    def submit(self, player, answer_text):
        """A player sends an answer. Returns CORRECT, INCORRECT, INVALID or MATCH_OVER."""
        if player not in self.scores:
            raise ValueError(f"Unknown player: {player}")
        if self.is_over():
            return MATCH_OVER

        problem = self.current_problem()
        result = check_answer(answer_text, problem["value"])

        if result == CORRECT:
            self.scores[player] += 1
            if self.scores[player] == self.target_score:
                self.winner = player
            else:
                self.round_number += 1

        return result

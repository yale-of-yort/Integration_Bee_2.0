from game.checker import CORRECT, check_answer

MIN_TARGET = 1
MAX_TARGET = 10
MATCH_OVER = "match_over"


class Match:
    def __init__(self, players, target_score, problems):
        if len(players) != 2:
            raise ValueError("A match needs exactly 2 players")
        if players[0] == "" or players[1] == "":
            raise ValueError("Players need names")
        if players[0] == players[1]:
            raise ValueError("Players need different names")

        # bool is checked because Python treats True as the int 1
        if isinstance(target_score, bool) or not isinstance(target_score, int):
            raise ValueError("The target score must be a whole number")
        if target_score < MIN_TARGET or target_score > MAX_TARGET:
            raise ValueError(f"The target score must be {MIN_TARGET} to {MAX_TARGET}")

        # longest match: both reach target - 1, then one more round decides it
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
        if self.is_over():
            return None
        return self.problems[self.round_number - 1]

    def is_over(self):
        return self.winner is not None

    def submit(self, player, answer_text):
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

"""Play a match in the terminal, two players sharing one keyboard.

Run:  python play_terminal.py

Whoever solves it first types their player number, a space, then the answer:
    1 pi/4        <- player 1 answers pi/4
    2 2*e - 4     <- player 2 answers 2*e - 4
"""

from game.checker import CORRECT, INCORRECT
from game.match import MAX_TARGET, MIN_TARGET, Match
from game.problems import load_problems, make_deck


def ask_for_target():
    """Keep asking until the player types a whole number in the allowed range."""
    while True:
        reply = input(f"First to how many points? ({MIN_TARGET}-{MAX_TARGET}): ")
        if reply.isdigit() and MIN_TARGET <= int(reply) <= MAX_TARGET:
            return int(reply)
        print("Please type a whole number in that range.")


def play_one_match():
    name1 = input("Player 1 name: ").strip() or "Player 1"
    name2 = input("Player 2 name: ").strip() or "Player 2"
    if name1 == name2:
        name2 = name2 + " (2)"
    target = ask_for_target()

    deck = make_deck(load_problems())
    match = Match([name1, name2], target, deck)
    names = {"1": name1, "2": name2}

    while not match.is_over():
        problem = match.current_problem()
        print()
        print(f"--- Round {match.round_number} ---   {name1} {match.scores[name1]} : {match.scores[name2]} {name2}")
        print(problem["text"])

        line = input("> ").strip()
        # "1 pi/4" -> player_number "1", answer "pi/4"
        player_number, _, answer = line.partition(" ")
        if player_number not in names:
            print("Start with 1 or 2, then a space, then your answer.")
            continue

        player = names[player_number]
        result = match.submit(player, answer)
        if result == CORRECT:
            print(f"Correct! {player} gets the point. The answer was {problem['answer']}")
        elif result == INCORRECT:
            print(f"Not quite, {player}. Keep trying!")
        else:
            print("Couldn't read that answer. Use things like pi/4, sqrt(2), ln(3), e^2")

    print()
    print(f"*** {match.winner} wins {match.scores[name1]} : {match.scores[name2]} ***")


def main():
    print("INTEGRAL RUSH: first to solve it gets the point!")
    while True:
        play_one_match()
        again = input("Play again? (y/n): ").strip().lower()
        if again != "y":
            print("Thanks for playing!")
            break


# Only start the game when this file is run directly, not when it is imported.
if __name__ == "__main__":
    main()

"""Phase 1 finale: play a match in the terminal, two players on one keyboard.

YOU WRITE THIS FILE, from scratch, using your three game/ modules.
No tests for this one: you test it by playing it.   Run:  python play_terminal.py

How players race on one keyboard: whoever solves it first types their player
number, a space, then the answer, and presses Enter.
    1 pi/4        <- player 1 answers pi/4
    2 2*e - 4     <- player 2 answers 2*e - 4

Outline (each line is roughly one small step; delete these comments as you go):
    1. Ask for both player names with input().
    2. Ask "first to how many?" and turn the reply into an int.
       What happens if they type "five"? Ask again instead of crashing.
    3. load_problems(), make_deck(...), and build a Match.
    4. Loop until match.is_over():
         - print the round number, the scores, and current_problem()["text"]
         - read a line; split it into the player number and the answer
         - match.submit(name, answer) and print a message for each result:
           correct / incorrect / invalid
         - on correct, also show the exact answer (the problem's "answer")
    5. Print the winner and final score. Ask "play again? (y/n)":
       that is your first "back to the home screen".

Bonus ideas: let players type "skip"; colour the output; time each round
with time.perf_counter() and print how long it took.
"""

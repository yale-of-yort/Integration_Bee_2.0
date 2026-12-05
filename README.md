# Integral Rush

A two-player online race to solve Calc 2 definite integrals. First to N correct answers wins.

**Start with [ROADMAP.md](ROADMAP.md).** It explains the plan, the tools, and what to do next.

## Project layout

```
data/integrals.json        81 Calc 2 problems with checked exact answers
game/checker.py            Phase 1: read and grade typed answers      (you write)
game/problems.py           Phase 1: load and shuffle problems         (you write)
game/match.py              Phase 1: scores, rounds, the winner        (you write)
play_terminal.py           Phase 1: play in the terminal              (you write)
tests/                     the spec for each file above
tests/stretch/             bonus tests, run only when you ask for them
```

## Run the tests

```
.venv\Scripts\python -m pytest tests/test_checker.py -x
```

Swap in `test_problems.py`, `test_match.py`, or `test_dataset.py`, or leave the file off to run everything.

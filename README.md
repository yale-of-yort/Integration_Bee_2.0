# Integration Bee

A two-player online race to solve Calc 2 definite integrals on a chalkboard. First to N correct answers wins.

**Start with [ROADMAP.md](ROADMAP.md).** It explains how to run the game, how the code fits together, and what's next.

## Quick start

```
.venv\Scripts\python -m uvicorn server.main:app --reload
```

Then open http://localhost:8000 in two browser tabs.

## Project layout

```
data/integrals.json   81 Calc 2 problems with checked exact answers
game/                 the rules, in plain Python (checker, problems, match)
server/               the web server (rooms, WebSocket messages)
static/               the chalkboard web page (HTML, CSS, JS)
play_terminal.py      play on one keyboard in the terminal
tests/                what each file promises to do (run: python -m pytest)
tests/stretch/        bonus tests for typing shorthand like 2pi
```

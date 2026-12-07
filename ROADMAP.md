# Integral Rush: Roadmap

*Working title. Pick a unique name before Phase 5, because a name nobody else uses is easier to find on Google.*

Two players join the same room online, see the same definite integral, and race to type the exact answer. The first correct answer scores a point. The first player to reach the target (any number from 1 to 10) wins and goes back to the home screen.

## Where things stand

| Phase | What | Status |
|---|---|---|
| 0 | Setup: VS Code, Git, venv, GitHub | Done |
| 1 | Game rules in Python, plus a terminal version | Done |
| 2 | Web server (Python, FastAPI + WebSockets) | Done |
| 3 | Chalkboard web page (HTML, CSS, JS) | Done |
| 4 | Make it solid (rematch, skip vote, spam limits...) | Next |
| 5 | Put it on the internet | After that |
| 6 | Extra ideas | Later |

The code is written to be read: short functions, plain `if` statements, and comments explaining *why*. A good way to learn it is to go file by file in the order under "Reading the code" and explain each part out loud.

## Run it on your computer

1. In VS Code's terminal, inside the project folder, start the server:
   ```
   .venv\Scripts\python -m uvicorn server.main:app --reload
   ```
   `--reload` restarts the server whenever you save a Python file.
2. Open **http://localhost:8000** in two browser tabs. Create a room in one tab, then join it with the code in the other, and race yourself.
3. Press **Ctrl+C** in the terminal to stop the server.

To play in the terminal instead: `.venv\Scripts\python play_terminal.py`

Run all the tests: `.venv\Scripts\python -m pytest`

## How the pieces fit

The Python game rules run on the server. The browser only draws the screen and passes along what you type.

```
 Player 1's browser                Server (Python)                   Player 2's browser
 ┌──────────────────┐   answer    ┌──────────────────────┐   answer   ┌──────────────────┐
 │ static/          │ ──────────▶ │ server/main.py       │ ◀───────── │ static/          │
 │ index.html       │ ◀────────── │ game/match.py        │ ──────────▶│ index.html       │
 │ style.css, app.js│  "ana +1"   │ game/checker.py      │  "ana +1"  │ style.css, app.js│
 └──────────────────┘             └──────────────────────┘            └──────────────────┘
```

This also stops cheating. The answers never leave the server until a round is over, so nobody can read them in the browser's DevTools.

## Reading the code (suggested order)

| # | File | What it does |
|---|---|---|
| 1 | `game/checker.py` | Turns typed text like `pi/4 - ln(2)/2` into a number, safely, and grades it. |
| 2 | `game/problems.py` | Loads `data/integrals.json` and shuffles it into a deck. |
| 3 | `game/match.py` | The rules: two players, scores, rounds, first to N wins. |
| 4 | `play_terminal.py` | The simplest way to use the three files above. |
| 5 | `server/rooms.py` | A room holds two players and their match. Also makes room codes. |
| 6 | `server/main.py` | The web server: receives messages from browsers and replies. |
| 7 | `static/index.html` | The four screens: home, waiting, race, results. |
| 8 | `static/style.css` | The chalkboard look: green board, brown frame, chalk text. |
| 9 | `static/app.js` | Switches screens, talks to the server, draws math with KaTeX. |
| 10 | `tests/` | Each test file shows exactly what its file promises to do. |

## Messages between the browser and the server

Every message is a small JSON object with a `type`:

| Direction | `type` | Other fields |
|---|---|---|
| browser → server | `create_room` | `name`, `target` |
| browser → server | `join_room` | `name`, `code` |
| browser → server | `answer` | `text`, `round` |
| server → browser | `room_created` | `code` |
| server → browser | `match_start` | `players`, `target` |
| server → browser | `round` | `round`, `scores`, `problem` (only `prompt` and `latex`, never the answer) |
| server → browser | `answer_result` | `result` (`incorrect` or `invalid`), sent only to the player who answered |
| server → browser | `point` | `player`, `scores`, `answer_latex` |
| server → browser | `match_over` | `winner`, `scores` |
| server → browser | `opponent_left` | (none) |
| server → browser | `error` | `message` |

To leave a room, the browser just closes its connection.

---

## Phase 4: Make it solid

- Rematch button on the results screen.
- A *skip* vote when both players are stuck.
- Limit answer spam (for example, 1 guess per second) on the server.
- Accept shorthand like `2pi`, `3sqrt(2)` and `π`. The tests are already written: `pytest tests/stretch/checker_stretch.py`.

## Phase 5: Go live

1. Make an account on **Render** and create a *Web Service* from your GitHub repository.
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn server.main:app --host 0.0.0.0 --port $PORT`

   After that, every `git push` updates the live site. The free tier works, but it sleeps when idle and takes about a minute to wake up.
2. Optional: buy a domain (about $10–15 a year) and point it at Render.
3. Submit the site to **Google Search Console**. Google can take days or weeks to list a new site. Until then, players join by link.

## Phase 6: Ideas for later

- *Quick match*: get paired with a random waiting player instead of using a code.
- Pick topics and difficulty when creating a room (`filter_problems` already exists).
- A worked solution shown after each round.
- More integrals (arc length and surface area have the fewest).
- Accounts, ratings and a leaderboard (needs a database).

---

## Dataset at a glance (`data/integrals.json`, 81 problems)

| Topic | Count |
|---|---|
| Integration by parts | 15 |
| Improper integrals | 14 |
| Volume of revolution (disks, washers, shells) | 13 |
| Trig integrals | 11 |
| Partial fractions | 8 |
| Trig substitution | 7 |
| Advanced u-substitution | 5 |
| Arc length | 5 |
| Surface area | 3 |

Each problem has a difficulty: 1 = warm-up, 2 = standard, 3 = hard. Every answer was checked numerically when the dataset was built. Volume, arc length and surface area problems were each checked two independent ways (for example, washers *and* shells). Nothing uses Calc 3.

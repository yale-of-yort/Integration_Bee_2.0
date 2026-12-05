# Integral Rush: Roadmap

*Working title. Pick a unique name before Phase 5, because a name nobody else uses is easier to find on Google.*

Two players join the same room online, see the same definite integral, and race to type the exact answer. The first correct answer scores a point. The first player to reach the target (3, 5, any number from 1 to 10) wins and goes back to the home screen.

## Who writes what

| Part | Language | Who |
|---|---|---|
| Game rules: checking answers, scoring, rounds | Python | **You** write it. I give you function stubs plus tests that describe the behavior. |
| Web server: rooms, sending messages between players | Python | **You** write it. I give you the outline, the message format and tests. |
| Web pages: screens, buttons, math display | HTML, CSS, JS | I give you templates with marked blanks (`/* YOU: ... */`). You fill them in. |
| Integral dataset | JSON | I made the first 81 and checked each one numerically. You can add more (the tests check new ones too). |

## The big idea: your Python never gets "translated"

The Python you write in Phase 1 **becomes the server** in Phase 2. JavaScript only draws the screen and passes typed answers to the server.

```
 Player 1's browser                Your server (Python)               Player 2's browser
 ┌──────────────────┐   answer    ┌──────────────────────┐   answer   ┌──────────────────┐
 │ HTML / CSS / JS  │ ──────────▶ │ FastAPI + WebSockets │ ◀───────── │ HTML / CSS / JS  │
 │ shows integral,  │ ◀────────── │ game/match.py        │ ──────────▶│ shows integral,  │
 │ input, scores    │  "ana +1"   │ game/checker.py      │  "ana +1"  │ input, scores    │
 └──────────────────┘             └──────────────────────┘            └──────────────────┘
```

This also stops cheating. If answers were checked in the browser, the answers would have to be sent to the browser, and anyone could open DevTools and read them. With the server checking, the browser never sees an answer until the round is over.

## Tools (all free)

| Tool | What it's for |
|---|---|
| **VS Code** + Microsoft's *Python* extension | Your editor. It runs tests from a sidebar and has a built-in terminal. |
| **Python 3.14** | Already installed on this computer. |
| **venv** | A private package folder for this project, so it doesn't clutter your whole computer. |
| **pytest** | Runs the tests that tell you whether your code works. |
| **Git + GitHub** | Saves every version of the project, and **syncs it between your devices**, so this project can't get stranded on one computer like the last one. |
| **FastAPI + Uvicorn** (Phase 2) | A Python web server with WebSocket support. WebSockets let the server push "your opponent scored" instantly. |
| **KaTeX** (Phase 3) | Renders the LaTeX in the dataset as real math in the browser, with stacked fractions and integral signs. Loaded from a link, so nothing to install. |
| **Render** (Phase 5) | Hosts the site on the real internet. The free tier works, but it sleeps when idle and takes about a minute to wake up. |

---

## Phase 0: Setup

**You learn:** the terminal, virtual environments, Git basics.

1. Install VS Code and Git. In PowerShell:
   - `winget install Microsoft.VisualStudioCode`
   - `winget install Git.Git`

   Then install the *Python* extension inside VS Code.
2. Open this project folder in VS Code. Use **Terminal → New Terminal**.
3. Create the venv and install packages:
   - `python -m venv .venv`
   - `.venv\Scripts\python -m pip install -r requirements.txt`
4. Run the tests: `.venv\Scripts\python -m pytest`. They should all **fail** with `NotImplementedError`. That's correct: you haven't written the code yet.
5. Make a GitHub account. Create a new private repository and push this folder to it. VS Code's *Source Control* tab can publish it for you.

**Done when:** `pytest` runs (and fails), and the code is on GitHub.

## Phase 1: Game rules in Python, played in the terminal

**You learn:** functions, dicts, lists, classes, exceptions, JSON, recursion, the `ast` module, testing, and why `eval()` is dangerous.

Work in this order. Each file explains itself at the top.

| Step | File you write | Make these tests pass |
|---|---|---|
| 1 | `game/checker.py` | `pytest tests/test_checker.py -x` |
| 2 | `game/problems.py` | `pytest tests/test_problems.py -x` |
| 3 | (none) | `pytest tests/test_dataset.py`. This uses your checker on all 81 real answers. |
| 4 | `game/match.py` | `pytest tests/test_match.py -x` |
| 5 | `play_terminal.py` | No tests. Play it against a friend on one keyboard. |
| Bonus | `game/checker.py` | `pytest tests/stretch/checker_stretch.py`. Accepts `2pi`, `3sqrt(2)` and `π`. |

`-x` stops at the first failing test. Fix it, run again, repeat. When you're stuck on a test for 20+ minutes, ask me for a **hint** rather than the answer, and I'll keep it to hints.

**Answer format players type:** whole numbers, `+ - * / ^`, parentheses, `pi`, `e`, `sqrt()`, `ln()`, trig functions and their inverses. **No decimals**, so answers have to be exact.

**Done when:** every test passes and a full first-to-3 match works in the terminal.

## Phase 2: The web server (still Python)

**You learn:** how the web works (HTTP vs. WebSockets), `async`/`await`, JSON messages, and keeping track of many games at once.

You'll write `server/main.py` and `server/rooms.py`. I'll provide:
- an outline of both files with stubs,
- tests that use FastAPI's test client to play a whole match through the server,
- a bare debug web page, so you can open two browser tabs and play against yourself.

**Room codes:** a player creates a room and gets a short code like `K7QP`. The other player enters the code to join. Each room holds one `Match` from Phase 1, unchanged.

**Message format (first draft).** This is the contract between your Python and the JavaScript, and every message is a small JSON object:

| Direction | `type` | Other fields |
|---|---|---|
| browser → server | `create_room` | `name`, `target` |
| browser → server | `join_room` | `name`, `code` |
| browser → server | `answer` | `text` |
| browser → server | `leave` | (none) |
| server → browser | `room_created` | `code` |
| server → browser | `match_start` | `players`, `target` |
| server → browser | `round` | `round`, `scores`, `problem`. `problem` holds **only** `id`, `prompt`, `latex`, never the answer. |
| server → browser | `answer_result` | `result` (`incorrect` / `invalid`). Sent only to the player who answered. |
| server → browser | `point` | `player`, `scores`, `answer_latex` |
| server → browser | `match_over` | `winner`, `scores` |
| server → browser | `opponent_left` | (none) |
| server → browser | `error` | `message` |

**Done when:** two browser tabs on your computer can play a full match through the server using the debug page.

## Phase 3: The real web pages (HTML, CSS, JS)

**You learn:** HTML structure, CSS layout, the DOM, events, `WebSocket` in JavaScript, and rendering math with KaTeX.

I give you templates with blanks. You fill them in for these screens (all on one page; JS shows and hides them):
1. **Home:** your name, *Create room* (choose first-to-N), *Join room* (enter code).
2. **Waiting:** shows the room code to send to a friend.
3. **Race:** the integral (KaTeX), an answer box with a live math preview, both scores, the round number.
4. **Results:** winner, final score, and a *Back to home* button.

**Done when:** the debug page is gone and the real one plays a full match on your computer.

## Phase 4: Make it solid

**You learn:** edge cases, which is where most real programming time goes.

- An opponent closes the tab mid-match: the other player is told and returns home.
- Rematch button. A *skip* vote when both players are stuck.
- Show the solved answer after every point.
- Limit answer spam (for example, 1 guess per second), and cap the length of names and messages.
- Works on a phone screen.

## Phase 5: Go live

**You learn:** deployment, domains, HTTPS, and how people find a site on Google (SEO).

1. Connect the GitHub repo to Render. Every `git push` then updates the live site.
2. Optional: buy a domain (about $10–15 a year) and point it at Render.
3. Add a good `<title>` and `<meta name="description">`, then submit the site to **Google Search Console**. Google can take days or weeks to list a new site. Until then, players join by link.

**Done when:** a friend on their own computer finds the site and beats you.

## Phase 6: Ideas for later

- *Quick match*: get paired with a random waiting player instead of using a code.
- Pick topics and difficulty when creating a room (`filter_problems` is already in Phase 1).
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

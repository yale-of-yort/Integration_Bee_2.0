"""The web server.

Run it from the project folder:
    .venv\\Scripts\\python -m uvicorn server.main:app --reload
then open http://localhost:8000 in two browser tabs and play yourself.

How it works:
  - Visiting "/" sends the browser our web page (static/index.html).
  - The page then opens a WebSocket to "/ws": a connection that stays open,
    so the server can send "your opponent scored" the moment it happens.
  - Every message, both ways, is a small JSON object with a "type".

Messages the browser sends:
    {"type": "create_room", "name": "ana", "target": 3}
    {"type": "join_room",   "name": "ben", "code": "KQPF"}
    {"type": "answer",      "text": "pi/4", "round": 2}
Messages the server sends:
    room_created, match_start, round, answer_result, point, match_over,
    opponent_left, error      (each one is built in a function below)

To leave a room, the browser just closes its WebSocket.
"""

from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from game.checker import CORRECT
from game.match import MAX_TARGET, MIN_TARGET, Match
from game.problems import load_problems, make_deck
from server.rooms import Room, new_room_code

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
MAX_NAME_LENGTH = 20

app = FastAPI()
# Files in static/ (style.css, app.js) are served at /static/...
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

PROBLEMS = load_problems()  # read the dataset once, when the server starts
rooms = {}                  # room code -> Room, for every room that is open


@app.get("/")
def home_page():
    return FileResponse(STATIC_DIR / "index.html")


# ---------- sending messages ----------

async def send(socket, message):
    """Send one message to one player. If they already left, skip it."""
    try:
        await socket.send_json(message)
    except Exception:
        pass


async def send_to_room(room, message):
    """Send the same message to everyone in the room."""
    for socket in list(room.sockets.values()):
        await send(socket, message)


async def send_error(socket, text):
    await send(socket, {"type": "error", "message": text})


async def send_round(room):
    """Show both players the current problem. Never include the answer!"""
    match = room.match
    problem = match.current_problem()
    await send_to_room(room, {
        "type": "round",
        "round": match.round_number,
        "scores": match.scores,
        "problem": {"prompt": problem["prompt"], "latex": problem["latex"]},
    })


# ---------- one connection per player ----------

@app.websocket("/ws")
async def play(socket: WebSocket):
    await socket.accept()
    room = None   # the room this player is in, once they create or join one
    name = None

    try:
        while True:
            message = await socket.receive_json()
            if not isinstance(message, dict):
                continue
            kind = message.get("type")

            if kind == "create_room" and room is None:
                room, name = await create_room(socket, message)
            elif kind == "join_room" and room is None:
                room, name = await join_room(socket, message)
            elif kind == "answer" and room is not None:
                await answer(room, name, socket, message)

    except WebSocketDisconnect:
        pass  # the player closed the tab or pressed "Back to home"
    finally:
        if room is not None:
            await leave_room(room, name)


def clean_name(raw_name):
    """Trim spaces and cut long names down to MAX_NAME_LENGTH characters."""
    return str(raw_name or "").strip()[:MAX_NAME_LENGTH]


async def create_room(socket, message):
    """Make a new room with this player in it. Returns (room, name)."""
    name = clean_name(message.get("name"))
    target = message.get("target")

    if name == "":
        await send_error(socket, "Type your name first.")
        return None, None
    # (bool is checked because Python treats True as the int 1)
    if isinstance(target, bool) or not isinstance(target, int) or not MIN_TARGET <= target <= MAX_TARGET:
        await send_error(socket, f"Pick a target from {MIN_TARGET} to {MAX_TARGET}.")
        return None, None

    room = Room(new_room_code(rooms), target)
    room.sockets[name] = socket
    rooms[room.code] = room
    await send(socket, {"type": "room_created", "code": room.code})
    return room, name


async def join_room(socket, message):
    """Add this player to a waiting room and start the match. Returns (room, name)."""
    name = clean_name(message.get("name"))
    code = str(message.get("code") or "").strip().upper()
    room = rooms.get(code)

    if name == "":
        await send_error(socket, "Type your name first.")
        return None, None
    if room is None:
        await send_error(socket, "There's no room with that code.")
        return None, None
    if len(room.sockets) == 2:
        await send_error(socket, "That room is already full.")
        return None, None
    if name in room.sockets:
        await send_error(socket, "That name is taken in this room. Pick another.")
        return None, None

    room.sockets[name] = socket
    players = list(room.sockets)  # the two names, creator first
    room.match = Match(players, room.target, make_deck(PROBLEMS))

    await send_to_room(room, {"type": "match_start", "players": players, "target": room.target})
    await send_round(room)
    return room, name


async def answer(room, name, socket, message):
    """Grade one answer and tell the players what happened."""
    match = room.match
    if match is None or match.is_over():
        return
    # If the other player already solved this round, ignore late answers to it.
    if message.get("round") != match.round_number:
        return

    problem = match.current_problem()
    result = match.submit(name, str(message.get("text", "")))

    if result != CORRECT:
        # Only the player who answered needs to know they missed.
        await send(socket, {"type": "answer_result", "result": result})
        return

    await send_to_room(room, {
        "type": "point",
        "player": name,
        "scores": match.scores,
        "answer_latex": problem["answer_latex"],
    })

    if match.is_over():
        await send_to_room(room, {"type": "match_over", "winner": match.winner, "scores": match.scores})
        rooms.pop(room.code, None)  # the room is finished, so free up its code
    else:
        await send_round(room)


async def leave_room(room, name):
    """A player disconnected: close the room and tell the other player."""
    room.sockets.pop(name, None)
    rooms.pop(room.code, None)
    # Only interrupt the other player if the match was still being played.
    if room.match is not None and not room.match.is_over():
        await send_to_room(room, {"type": "opponent_left"})

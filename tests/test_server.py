"""Tests for server/main.py: two pretend players play through the real server.

TestClient runs the server inside the test, so nothing needs to be started.
"""
from fastapi.testclient import TestClient

from server.main import app, rooms

client = TestClient(app)


def answer_for(code):
    """Peek at the server's match to find the right answer (only tests can do this)."""
    return rooms[code].match.current_problem()["answer"]


def start_match(ana, ben, target=3):
    """ana creates a room, ben joins it. Returns the room code."""
    ana.send_json({"type": "create_room", "name": "ana", "target": target})
    created = ana.receive_json()
    assert created["type"] == "room_created"
    code = created["code"]

    ben.send_json({"type": "join_room", "name": "ben", "code": code.lower()})
    for player in (ana, ben):
        start = player.receive_json()
        assert start == {"type": "match_start", "players": ["ana", "ben"], "target": target}
        first_round = player.receive_json()
        assert first_round["type"] == "round"
        assert first_round["round"] == 1
    return code


def test_home_page_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "Integral Rush" in response.text


def test_round_never_contains_the_answer():
    with client.websocket_connect("/ws") as ana, client.websocket_connect("/ws") as ben:
        ana.send_json({"type": "create_room", "name": "ana", "target": 3})
        code = ana.receive_json()["code"]
        ben.send_json({"type": "join_room", "name": "ben", "code": code})
        ben.receive_json()               # match_start
        round_message = ben.receive_json()
        assert set(round_message["problem"]) == {"prompt", "latex"}


def test_wrong_answer_only_goes_to_that_player():
    with client.websocket_connect("/ws") as ana, client.websocket_connect("/ws") as ben:
        start_match(ana, ben)
        ben.send_json({"type": "answer", "text": "12345", "round": 1})
        assert ben.receive_json() == {"type": "answer_result", "result": "incorrect"}
        ben.send_json({"type": "answer", "text": "pi/", "round": 1})
        assert ben.receive_json() == {"type": "answer_result", "result": "invalid"}


def test_full_match_first_to_two():
    with client.websocket_connect("/ws") as ana, client.websocket_connect("/ws") as ben:
        code = start_match(ana, ben, target=2)

        # Round 1: ana solves it. Both players hear about it, then get round 2.
        ana.send_json({"type": "answer", "text": answer_for(code), "round": 1})
        for player in (ana, ben):
            point = player.receive_json()
            assert point["type"] == "point"
            assert point["player"] == "ana"
            assert point["scores"] == {"ana": 1, "ben": 0}
            assert player.receive_json()["round"] == 2

        # Round 2: ana solves it again and wins.
        ana.send_json({"type": "answer", "text": answer_for(code), "round": 2})
        for player in (ana, ben):
            assert player.receive_json()["type"] == "point"
            over = player.receive_json()
            assert over == {"type": "match_over", "winner": "ana", "scores": {"ana": 2, "ben": 0}}

        assert code not in rooms  # finished rooms are cleaned up


def test_late_answer_for_an_old_round_is_ignored():
    with client.websocket_connect("/ws") as ana, client.websocket_connect("/ws") as ben:
        code = start_match(ana, ben)
        old_answer = answer_for(code)
        ana.send_json({"type": "answer", "text": old_answer, "round": 1})
        for player in (ana, ben):
            player.receive_json()  # point
            player.receive_json()  # round 2
        # ben was a moment too slow: his round-1 answer must not score.
        ben.send_json({"type": "answer", "text": old_answer, "round": 1})
        ben.send_json({"type": "answer", "text": "12345", "round": 2})
        assert ben.receive_json() == {"type": "answer_result", "result": "incorrect"}
        assert rooms[code].match.scores == {"ana": 1, "ben": 0}


def test_join_errors():
    with client.websocket_connect("/ws") as ana, client.websocket_connect("/ws") as ben:
        ben.send_json({"type": "join_room", "name": "ben", "code": "ZZZZ"})
        assert ben.receive_json()["type"] == "error"

        ana.send_json({"type": "create_room", "name": "ana", "target": 3})
        code = ana.receive_json()["code"]
        ben.send_json({"type": "join_room", "name": "ana", "code": code})
        assert ben.receive_json()["type"] == "error"   # name taken

        ben.send_json({"type": "join_room", "name": "", "code": code})
        assert ben.receive_json()["type"] == "error"   # no name


def test_bad_target_is_an_error():
    with client.websocket_connect("/ws") as ana:
        for target in [0, 11, "3", True, None]:
            ana.send_json({"type": "create_room", "name": "ana", "target": target})
            assert ana.receive_json()["type"] == "error"


def test_opponent_leaving_is_reported():
    with client.websocket_connect("/ws") as ana:
        with client.websocket_connect("/ws") as ben:
            code = start_match(ana, ben)
        # ben's connection closed when his "with" block ended
        assert ana.receive_json() == {"type": "opponent_left"}
        assert code not in rooms

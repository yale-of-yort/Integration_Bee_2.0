"""Rooms: a room holds up to two players and, once both are in, their Match."""

import random
import string


class Room:
    def __init__(self, code, target):
        self.code = code        # the 4-letter code players type to join, like "KQPF"
        self.target = target    # first to this many points wins
        self.sockets = {}       # player name -> that player's WebSocket connection
        self.match = None       # becomes a Match when the second player joins


def new_room_code(codes_in_use):
    """Make a random 4-letter code that no other room is using."""
    while True:
        code = ""
        for _ in range(4):
            code += random.choice(string.ascii_uppercase)
        if code not in codes_in_use:
            return code

"""The main loop, the current screen and the player's own rooms."""
import asyncio
import json
import math
import sys

import pygame

from . import audio, store
from .editor import Editor
from .themed_furniture import FURNITURE
from .themed_items import THINGS
from .menu import MODES, Menu
from .play import Play
from .room import FLOORS, MAX_SIZE, MIN_SIZE, WALLS
from .rooms import BUILD_AFTER, ROOMS, WORLDS, furnish, surprise
from .settings import FPS, SCREEN_H, SCREEN_W, TITLE


def clean(room):
    """A saved room with everything this version does not know left out; None if it is unusable."""
    try:
        out = {"name": str(room["name"]), "walls": int(room["walls"]) % len(WALLS), "floor": int(room["floor"]) % len(FLOORS),
               "furniture": [], "things": []}
        for side in "wd":
            out[side] = min(max(int(room[side]), MIN_SIZE), MAX_SIZE)
        for name, x, z, flip in room["furniture"]:
            if name in FURNITURE:
                out["furniture"].append([name, float(x), float(z), int(flip)])
        for name, x, y, z in room["things"]:
            if name in THINGS:
                out["things"].append([name, float(x), float(y), float(z)])
        return out
    except (KeyError, TypeError, ValueError):
        return None


class Game:
    def __init__(self):
        pygame.init()
        audio.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()
        self.running = True
        self.rooms, self.done, self.mode = [], [], "Relax"
        self.best = {}               # room name: seconds, from the stopwatch mode
        self.half = {}               # room name: how far it is tidied, see Play.keep()
        try:
            saved = json.loads(store.load("rooms") or "{}")
            self.rooms = [r for r in map(clean, saved.get("rooms", [])) if r]
            self.done = [str(n) for n in saved.get("done", [])]
            self.mode = saved.get("mode") if saved.get("mode") in list(MODES) else "Relax"
            self.best = {str(n): float(t) for n, t in saved.get("best", {}).items()}
            self.half = dict(saved.get("half", {}))
        except (ValueError, AttributeError, TypeError):
            pass
        self.worlds()

    # ---- levels ----
    def is_open(self, level):
        """A level opens when the one before it is done; a level once done stays open."""
        n = ROOMS.index(level)
        return n == 0 or ROOMS[n - 1]["name"] in self.done or level["name"] in self.done

    def can_build(self):
        return all(r["name"] in self.done for r in ROOMS[:BUILD_AFTER])

    def after(self, room):
        """What follows a finished level: (label, action, message), or None."""
        if room.get("surprise"):
            return "Another one", self.surprise, ""
        if room in ROOMS[:-1]:
            n = ROOMS.index(room) + 1
            old, new = room.get("world"), ROOMS[n].get("world")
            message = f"Next world: {new}" if new != old else ""
            if n == BUILD_AFTER:
                message = "Now you can build your own rooms!   " + message
            return "Next level", lambda: self.play(ROOMS[n], self.menu), message
        if room in ROOMS and self.can_build():
            return "Build a room", lambda: self.edit(self.new_room()), f"You did it: all {len(ROOMS)} levels are done!"
        return None

    # ---- the player's rooms ----
    def save_rooms(self):
        store.save("rooms", json.dumps({"rooms": self.rooms, "done": self.done, "mode": self.mode, "best": self.best, "half": self.half}))

    def new_room(self):
        used = [r["name"] for r in self.rooms]
        n = next(n for n in range(1, len(used) + 2) if f"My room {n}" not in used)
        room = {"name": f"My room {n}", "w": 7, "d": 6, "walls": n % 5, "floor": 0, "furniture": [], "things": []}
        self.rooms.append(room)
        self.save_rooms()
        return room

    def delete_room(self, room):
        self.rooms = [r for r in self.rooms if r is not room]
        self.done = [n for n in self.done if n != room["name"]]
        self.best.pop(room["name"], None)
        self.half.pop(room["name"], None)
        self.save_rooms()

    def finished(self, room, seconds):
        """Returns whether this was a new best time. Surprise rooms are gone afterwards and leave no trace."""
        name = room["name"]
        if room.get("surprise"):
            return False
        self.half.pop(name, None)
        if name not in self.done:
            self.done.append(name)
        best = self.mode == "Stopwatch" and seconds < self.best.get(name, math.inf)
        if best:
            self.best[name] = round(seconds, 1)
        self.save_rooms()
        return best

    # ---- screens ----
    def worlds(self):
        self.scene = Menu(self)

    def menu(self, room):
        """The cards among which this room is."""
        self.scene = Menu(self, next((n for n, w in enumerate(WORLDS) if room in w["levels"]), None if room.get("surprise") else "mine"))

    def play(self, room, back):
        """back(room) opens the screen to return to."""
        self.scene = Play(self, furnish(room), lambda: back(room))

    def surprise(self):
        self.play(surprise(), self.menu)

    def edit(self, room):
        self.half.pop(room["name"], None)            # its places may change
        self.scene = Editor(self, room, lambda: self.menu(room))

    async def run(self):
        """The loop is async so the browser gets control back every frame."""
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, .05)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.running = False
                else:
                    self.scene.handle(e)
            self.scene.update(dt)
            self.scene.draw(self.screen)
            pygame.display.flip()
            await asyncio.sleep(0)
        if sys.platform != "emscripten":
            pygame.quit()

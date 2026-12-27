"""The main loop, the current screen and the player's own rooms."""
import asyncio
import json
import sys

import pygame

from . import audio, store
from .editor import Editor
from .furniture import FURNITURE
from .items import THINGS
from .menu import Menu
from .play import Play
from .room import FLOORS, MAX_SIZE, MIN_SIZE, WALLS
from .rooms import BUILD_AFTER, ROOMS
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
        try:
            saved = json.loads(store.load("rooms") or "{}")
            self.rooms = [r for r in map(clean, saved.get("rooms", [])) if r]
            self.done = [str(n) for n in saved.get("done", [])]
        except (ValueError, AttributeError, TypeError):
            self.rooms, self.done = [], []
        self.menu()

    # ---- levels ----
    def is_open(self, n):
        """Level n opens when the one before it is done; a level once done stays open."""
        return n == 0 or ROOMS[n - 1]["name"] in self.done or ROOMS[n]["name"] in self.done

    def levels_done(self):
        return sum(r["name"] in self.done for r in ROOMS)

    def can_build(self):
        return all(r["name"] in self.done for r in ROOMS[:BUILD_AFTER])

    def after(self, room):
        """What follows a finished level: (label, action, message), or None."""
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
        store.save("rooms", json.dumps({"rooms": self.rooms, "done": self.done}))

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
        self.save_rooms()

    def finished(self, room):
        if room["name"] not in self.done:
            self.done.append(room["name"])
            self.save_rooms()

    # ---- screens ----
    def menu(self, *_):
        self.scene = Menu(self)

    def play(self, room, back):
        """back(room) opens the screen to return to."""
        self.scene = Play(self, room, lambda: back(room))

    def edit(self, room):
        self.scene = Editor(self, room, self.menu)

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

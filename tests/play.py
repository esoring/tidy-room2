"""Plays the whole game with mouse events, without a window:  python tests/play.py"""
import math
import os
import sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame

from tidyroom.game import AGAIN, REST, Game
from tidyroom.settings import SCREEN_H, SCREEN_W

g = Game()
shots = sys.argv[1] if len(sys.argv) > 1 else None      # folder for screenshots


def ev(kind, pos):
    g.handle(pygame.event.Event(kind, pos=pos, button=1))


def wait(seconds):
    for _ in range(int(seconds * 60)):
        g.update(1 / 60)
        g.draw()


def shot(name):
    if shots:
        pygame.image.save(g.screen, f"{shots}/{name}.png")


def drag(item, to):
    ev(pygame.MOUSEBUTTONDOWN, item.middle())
    assert g.held is item, f"picked {g.held and g.held.name} instead of {item.name}"
    ev(pygame.MOUSEMOTION, (to[0] - g.grab[0], to[1] - g.grab[1]))
    wait(.4)


wait(.2)
shot("start")
assert len(g.slots) == len(g.items)

# dropped anywhere, a thing stays loose, comes to rest in view and can be picked up again
for to in ((0, 0), (SCREEN_W, SCREEN_H), (600, 100), (420, 450), (900, 300), (560, 420)):
    drag(g.items[0], to)
    ev(pygame.MOUSEBUTTONUP, to)
    wait(1)
    assert g.items[0] in g.loose and g.items[0].goal in REST, to
ev(pygame.MOUSEBUTTONUP, (5, 5))         # letting go of nothing does nothing

for n, item in enumerate(g.items):
    drag(item, item.goal)
    at = g.place_for(item)[1]
    ev(pygame.MOUSEMOTION, (at[0] - g.grab[0] + 25, at[1] - g.grab[1] - 25))
    wait(.4)
    if item.name == "teddy":
        shot("placing")
    ev(pygame.MOUSEBUTTONUP, at)
    wait(.8)
    assert item.slot and len(g.loose) == 11 - n, item.name
assert len({i.slot for i in g.items}) == 12
wait(2)
shot("done")
ev(pygame.MOUSEBUTTONDOWN, AGAIN.center)
assert len(g.loose) == 12 and all(i.slot is None for i in g.items)

# the keyboard alone finishes the room too
for _ in range(12):
    g.key(pygame.K_RIGHT)
    g.key(pygame.K_SPACE)
assert not g.loose
wait(2)
g.key(pygame.K_RETURN)
assert len(g.loose) == 12
assert min(math.dist(a.start, b.start) for a in g.items for b in g.items if a is not b) > 42
print("ok")

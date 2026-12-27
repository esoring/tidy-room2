"""Plays the game with mouse events, without a window:  python tests/play.py [folder for screenshots]"""
import json
import math
import os
import random
import sys
import tempfile
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame

from tidyroom import store

store.FOLDER = tempfile.mkdtemp()        # never touch the player's own rooms

from tidyroom import editor, menu, play
from tidyroom.furniture import FURNITURE
from tidyroom.game import Game
from tidyroom.items import THINGS
from tidyroom.room import Room
from tidyroom.rooms import BUILD_AFTER, ROOMS

random.seed(3)
g = Game()
# ---- at first only level 1 is open, and building is locked
for card, room, own in g.scene.cards():
    here = g.scene
    g.scene.tap(card.center)
    assert (g.scene is here) == (room is not ROOMS[0]), room
    g.menu()
assert not g.rooms
assert len(ROOMS) == len({r["name"] for r in ROOMS}) == 50
shots = sys.argv[1] if len(sys.argv) > 1 else None


def ev(kind, pos, rel=(0, 0)):
    g.scene.handle(pygame.event.Event(kind, pos=pos, button=1, rel=rel))


def press(pos):
    ev(pygame.MOUSEBUTTONDOWN, pos)


def release(pos):
    ev(pygame.MOUSEBUTTONUP, pos)


def tap(pos):
    press(pos)
    release(pos)


def wait(seconds):
    for _ in range(int(seconds * 60)):
        g.scene.update(1 / 60)
    g.scene.draw(g.screen)


def shot(name):
    if shots:
        pygame.image.save(g.screen, f"{shots}/{name}.png")


def no_stacks(s):
    """No untidied thing overlaps another one."""
    for n, a in enumerate(s.loose):
        for b in s.loose[n + 1:]:
            assert not a.body().colliderect(b.body()), f"{a.name} lies on {b.name}"


def look_at(s, x, y):
    s.cam.speed, s.cam.target = (0, 0), None
    s.cam.move(x - 600 - s.cam.x, y - 400 - s.cam.y)


def carry(s, item, to):
    """Pick the item up and hold it over a point of the room, scrolling there."""
    look_at(s, *item.pos)
    x, y = item.middle()
    press((x - s.cam.x, y - s.cam.y))
    assert s.held, f"could not pick up {item.name}"
    look_at(s, *to)
    pos = to[0] - s.grab[0] - s.cam.x, to[1] - s.grab[1] - s.cam.y
    s.carry(pos)
    return pos


# ---- every built-in room: valid, scattered without stacks, and playable to the end
for level, data in enumerate(ROOMS):
    assert g.is_open(level) and g.can_build() == (level >= BUILD_AFTER)
    assert level + 1 == len(ROOMS) or not g.is_open(level + 1)
    room = Room(data)
    for p in room.pieces:
        assert room.fits(p, ignore=p), (data["name"], p.name, p.x, p.z)
    assert Room({**data, "things": [[n, 0, 0, 0] for n in data["scatter"]]}).problem() is None, data["name"]
    g.play(data, g.menu)
    s = g.scene
    assert len(s.items) == len(data["scatter"])
    no_stacks(s)

    # dropped right on top of other things, a thing always ends up beside them
    for _ in range(25):
        a, b = random.sample(s.loose, 2)
        pos = carry(s, a, b.goal)
        held, at = s.held, s.place_for(s.held)
        release(pos)
        assert not s.held and (held.slot or held in s.loose)
        no_stacks(s)
    # and so it does when it is let go outside the room
    pos = carry(s, s.loose[0], (0, 0))
    release(pos)
    no_stacks(s)
    wait(1)
    shot("play_" + data["name"].replace(" ", "_"))

    for _ in range(300):
        if not s.loose:
            break
        item = s.loose[0]
        x, y = s.place_for(item)[4]
        pos = carry(s, item, (x, y))
        held = s.held
        blocked = s.place_for(held)[1]
        release(pos)
        assert blocked != bool(held.slot), held.name
        wait(.1)
    assert not s.loose, data["name"]
    assert len({i.slot for i in s.items}) == len(s.items)
    wait(2.2)
    shot("done_" + data["name"].replace(" ", "_"))
    assert data["name"] in g.done
    if level + 1 < len(ROOMS):
        tap(play.NEXT.center)
        assert g.scene.data is ROOMS[level + 1]
        if level in (4, 16, 33):
            g.menu()
            for _ in range(8):
                wait(.05)
            shot(f"menu_levels{level}")
assert g.can_build() and s.next[0] == "Build a room"
tap(play.AGAIN.center)
assert len(s.loose) == len(s.items)

# ---- swiping moves the view, and it stops at the edge
look_at(s, 1200, 800)
x, y = s.cam.x, s.cam.y
s.loose, keep = [], s.loose              # nothing under the finger
press((600, 400))
ev(pygame.MOUSEMOTION, (500, 350), (-100, -50))
assert (s.cam.x, s.cam.y) == (x + 100, y + 50)
release((500, 350))
wait(1)
assert s.cam.x > x + 100                 # it glides on
s.cam.move(99999, 99999)
assert s.cam.x == s.room.size[0] - 1200 and s.cam.y == s.room.size[1] - 800
s.loose = keep

# ---- a proper place is blocked while an untidied thing lies on it
bed = {"name": "t", "w": 6, "d": 5, "walls": 0, "floor": 0, "furniture": [["bed", 1, 0, 0], ["basket", .1, 3, 0]],
       "things": [["brown teddy", 4, 0, 4], ["purple sock", 1.8, .7, 1.2]]}
g.play(bed, g.menu)
s = g.scene
bear, sock = s.items
assert sock.on is s.room.pieces[0] and bear.on is None
pos = carry(s, bear, s.place_for(bear)[4])
assert s.place_for(bear)[1]
wait(.3)
shot("blocked")
release(pos)
assert bear.slot is None
no_stacks(s)
release(carry(s, sock, s.room.px(5, 0, 3)))
wait(.5)
release(carry(s, bear, s.place_for(bear)[4]))
assert bear.slot
g.menu()

# ---- build a room by hand
wait(.2)
shot("menu")
for there in (True, False, True):
    tap(menu.JUMP.center)
    assert g.scene.at_mine() == there
new = next(c for c, r, own in g.scene.cards() if r is None)
tap(new.center)
e = g.scene
assert isinstance(e, editor.Editor) and g.rooms == [e.data]


def panel(name):
    """Scroll the panel to a thing and return its position on the screen."""
    n = e.names().index(name)
    e.scroll[e.tab] = 0
    e.scroll_panel(n * editor.CELL - 400)
    return n * editor.CELL - e.scroll[e.tab] + 80, 710


tap(editor.PLAY.center)
assert g.scene is e and e.message                 # an empty room cannot be played
for start in range(0, len(FURNITURE), 19):        # a tap finds a free place for everything
    names = list(FURNITURE)[start:start + 19]
    e.data["w"] = e.data["d"] = 9
    e.changed()
    for name in names:
        tap(panel(name))
    assert [f[0] for f in e.data["furniture"]] == names, e.message
    for p in e.room.pieces:
        assert e.room.fits(p, ignore=p), p.name
    wait(.1)
    shot(f"editor_full{start}")
    while e.data["furniture"]:
        e.sel = ("furniture", 0)
        tap(editor.REMOVE.center)
e.data["w"], e.data["d"] = 7, 6
e.changed()


def drag(a, b):
    press(a)
    for i in range(1, 9):
        ev(pygame.MOUSEMOTION, (a[0] + (b[0] - a[0]) * i / 8, a[1] + (b[1] - a[1]) * i / 8), ((b[0] - a[0]) / 8, (b[1] - a[1]) / 8))
    release(b)


drag(panel("crate"), (600, 400))
assert [f[0] for f in e.data["furniture"]] == ["crate"]
drag(panel("sofa"), (600, 400))                   # on top of the crate: refused
assert len(e.data["furniture"]) == 1 and e.message
before = list(e.data["furniture"][0])
crate = e.room.rect(e.room.pieces[0])
c = crate.centerx - e.cam.x, crate.centery - e.cam.y + 20
drag(c, (c[0] + 200, c[1]))
assert e.data["furniture"][0] != before
tap(editor.TURN.center)
assert e.data["furniture"][0][3] == 1
for target in (300, 900):                         # wall pieces go to the nearer wall
    drag(panel("shelf"), (target, 300))
assert [f[3] for f in e.data["furniture"][1:]] == [1, 0], e.data["furniture"]

tap(editor.TABS["Things"].center)
for name in ("ball", "ball", "star block", "red book", "duck"):
    drag(panel(name), (560, 440))                 # all on the same point
assert len(e.data["things"]) == 5
tap(editor.PLAY.center)
assert g.scene is e and "bathtub" in e.message    # the duck has no place
tap(editor.REMOVE.center)                         # it is still selected
assert [t[0] for t in e.data["things"]] == ["ball", "ball", "star block", "red book"]
tap(editor.TABS["Room"].center)
for n in range(len(editor.SETTINGS)):
    tap((n * editor.CELL + 80, 710))
wait(.2)
shot("editor")
tap(editor.PLAY.center)
s = g.scene
assert isinstance(s, play.Play) and len(s.items) == 4
no_stacks(s)
for _ in range(4):
    g.scene.key(pygame.K_RIGHT)
    g.scene.key(pygame.K_SPACE)
assert not s.loose
tap(play.MENU.center)
assert isinstance(g.scene, editor.Editor)

# furniture put on things pushes them aside
e = g.scene
tap(editor.TABS["Furniture"].center)
ball = e.room.px(*e.data["things"][0][1:])
drag(panel("table"), (ball[0] - e.cam.x, ball[1] - e.cam.y))
for t in e.data["things"]:
    spots = [at for _, _, at, _ in e.room.spots()]
    assert min(math.dist(t[1:], at) for at in spots) < .01

# ---- rooms are still there after a restart, and a broken save does no harm
saved = json.loads(json.dumps(g.rooms))
g = Game()
assert g.rooms == saved and "Bedroom" in g.done
assert isinstance(g.scene, menu.Menu)
g.scene.move(99999)
wait(.3)
shot("menu_own")
mine = next(c for c, r, own in g.scene.cards() if own)
delete = g.scene.buttons(mine)[1].center
tap(delete)
assert len(g.rooms) == 1                          # asks first
tap(delete)
assert not g.rooms
for bad in ("{", "[]", '{"rooms": [{"name": 1}, 5]}', '{"rooms": 3}'):
    store.save("rooms", bad)
    assert Game().rooms == []
assert all(any(kind in k.slots for k in FURNITURE.values()) for kind, _ in THINGS.values())
print("ok")

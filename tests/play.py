"""Plays the game with mouse events, without a window:

    python tests/play.py [folder for screenshots] [part/parts]

Playing all levels takes a few minutes; 1/4, 2/4, 3/4 and 4/4 can run at the same time instead.
"""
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
from tidyroom.game import Game
from tidyroom.room import Room
from tidyroom.rooms import BUILD_AFTER, ROOMS, WORLDS, furnish
from tidyroom.themed_furniture import FURNITURE
from tidyroom.themed_items import THINGS

random.seed(3)
g = Game()
# ---- at first only level 1 is open, and building is locked
for view in (None, 0):
    for n in range(len(menu.Menu(g, view).cards())):
        g.scene = here = menu.Menu(g, view)
        card, what, x = here.cards()[n]
        here.tap(card.center)
        assert (g.scene is here) == (n > 0), x["name"]
g.worlds()
here = g.scene
here.tap(menu.RIGHT.center)
assert g.scene is here and here.message and not g.rooms
assert len(ROOMS) == len({r["name"] for r in ROOMS}) == 200
assert sum(len(w["levels"]) for w in WORLDS) == 200
shots = sys.argv[1] if len(sys.argv) > 1 else None
part, parts = map(int, sys.argv[2].split("/")) if len(sys.argv) > 2 else (1, 1)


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


def finish(s):
    """Tidy the rest with the keyboard."""
    for _ in range(400):
        if s.loose:
            s.key(pygame.K_RIGHT)
            s.key(pygame.K_SPACE)
    assert not s.loose


# ---- every built-in room: valid, scattered without stacks, and playable to the end
for level, data in enumerate(ROOMS):
    if level % parts != part - 1:
        continue
    g.done = [r["name"] for r in ROOMS[:level]]
    assert g.is_open(data) and g.can_build() == (level >= BUILD_AFTER)
    assert level + 1 == len(ROOMS) or not g.is_open(ROOMS[level + 1])
    furnish(data)
    assert len(data["scatter"]) >= 6
    room = Room(data)
    for p in room.pieces:
        assert room.fits(p, ignore=p), (data["name"], p.name, p.x, p.z)
    assert Room({**data, "things": [[n, 0, 0, 0] for n in data["scatter"]]}).problem() is None, data["name"]
    g.play(data, g.menu)
    s = g.scene
    assert len(s.items) == len(data["scatter"])
    no_stacks(s)

    # dropped right on top of other things, a thing always ends up beside them
    for _ in range(25 if level < 10 else 8):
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
        if blocked:                       # put it on the floor, away from the places that may be blocked by it
            clear = random.choice([p for p in s.room.spots() if p[3] is None])
        release(pos)
        if blocked and held.on:
            release(carry(s, held, clear[:2]))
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
        g.scene.leave()
        assert isinstance(g.scene, menu.Menu) and data["name"] not in g.half
        if level in (4, 16, 33, 90, 150):
            for name, open_menu in (("levels", None), ("worlds", g.worlds)):
                if open_menu:
                    open_menu()
                for _ in range(8):
                    wait(.05)
                shot(f"menu_{name}{level}")
if part != 1:
    print("ok")
    sys.exit()

g.done = [r["name"] for r in ROOMS[:-1]]
g.finished(ROOMS[-1], 60)
assert g.can_build() and g.after(ROOMS[-1])[0] == "Build a room"

# ---- a half tidied room is still so after a restart, with the clock, and starts anew on request
g.mode = "Stopwatch"
g.play(ROOMS[5], g.menu)
s = g.scene
for _ in range(7):
    s.key(pygame.K_RIGHT)
    s.key(pygame.K_SPACE)
wait(3)
kept = sorted((i.name, i.goal, bool(i.slot)) for i in s.items)
s.leave()
g = Game()
assert g.mode == "Stopwatch" and ROOMS[5]["name"] in g.half
g.play(ROOMS[5], g.menu)
s = g.scene
assert sorted((i.name, i.goal, bool(i.slot)) for i in s.items) == kept and 0 < len(s.loose) == sum(not tidy for *_, tidy in kept) < len(kept)
assert 2.9 < s.seconds < 3.1
no_stacks(s)
wait(.1)
shot("stopwatch")
finish(s)
assert s.record and ROOMS[5]["name"] in g.best and ROOMS[5]["name"] not in g.half
wait(1.5)
shot("stopwatch_done")
good = {"seconds": 1, "things": [[n, 0] for n in ROOMS[5]["scatter"]]}
for bad in ({}, 5, None, good, {"seconds": 1, "things": [["ball", 0]]}, {**good, "things": [[n, 999] for n in ROOMS[5]["scatter"]]}):
    g.half = {ROOMS[5]["name"]: bad}
    g.play(ROOMS[5], g.menu)
    assert len(g.scene.loose) == len(ROOMS[5]["scatter"])
g.half = {}

# ---- surprise rooms can always be played and leave no trace
for n in range(12):
    before = json.dumps([g.done, g.best, g.half])
    g.surprise()
    s = g.scene
    assert len(s.items) >= 6
    no_stacks(s)
    finish(s)
    assert s.next[0] == "Another one" and json.dumps([g.done, g.best, g.half]) == before
s.leave()
assert g.scene.view is None

# ---- the modes take turns; at night the room is dark except around the lamp
assert g.mode == "Stopwatch"
g.scene.tap(menu.LEFT.center)
assert g.mode == "Night"
g.play(ROOMS[9], g.menu)
s = g.scene
ev(pygame.MOUSEMOTION, (700, 420))
wait(.1)
assert sum(g.screen.get_at((60, 760))[:3]) < sum(g.screen.get_at((700, 420))[:3])
shot("night")
for x, y in ((0, 0), (1199, 799), (-900, 300), (600, 2000)):          # each pixel darkened once, wherever the lamp is
    white = pygame.Surface((1200, 800))
    white.fill((255, 255, 255))
    play.nightfall(white, x, y)
    assert all(min(white.get_at((a, b))[:3]) >= 30 for a in range(0, 1200, 7) for b in range(0, 800, 7))
    assert white.get_at((600, 400))[:3] == play.NIGHT
s.leave()
g.worlds()
g.scene.tap(menu.LEFT.center)
assert g.mode == "Relax"
g.play(ROOMS[-1], g.menu)
s = g.scene
finish(s)
wait(1.5)
tap(play.AGAIN.center)
assert len(s.loose) == len(s.items) > 0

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
g.worlds()

# ---- build a room by hand
tap(menu.RIGHT.center)
assert g.scene.view == "mine"
tap(g.scene.cards()[-1][0].center)
e = g.scene
assert isinstance(e, editor.Editor) and g.rooms == [e.data]


def panel(name):
    """Scroll the panel to a thing and return its position on the screen."""
    e.theme = next(n for n, w in enumerate(WORLDS) if name in w["pieces"] or any(THINGS.get(name, "?")[0] in FURNITURE[p].slots for p in w["pieces"]))
    n = e.names().index(name)
    e.scroll[e.tab] = 0
    e.scroll_panel(n * editor.CELL - 400)
    return n * editor.CELL - e.scroll[e.tab] + 80, 710


tap(editor.PLAY.center)
assert g.scene is e and e.message                 # an empty room cannot be played
for start in range(0, len(FURNITURE), 19):        # a tap finds a free place for everything
    names = list(FURNITURE)[start:start + 19]
    e.data["w"] = e.data["d"] = 12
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
walls = e.data["walls"]
tap(editor.AFTER.center)                          # another theme changes the walls and the floor
assert e.data["walls"] != walls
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
tap(menu.RIGHT.center)
wait(.3)
shot("menu_own")
mine = next(c for c, what, _ in g.scene.cards() if what == "own")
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

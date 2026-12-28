"""A room: its furniture, where things may lie, and its picture.

A room is made from plain data, so it can be saved:
    {"name": ..., "w": 6, "d": 5, "walls": 0, "floor": 0,
     "furniture": [[kind, x, z, turned], ...], "things": [[name, x, y, z], ...]}
"""
import math
import random
from functools import lru_cache

import pygame

from .art import WHITE, Pen, dark, heart, iso, light, mix, oval, star
from .furniture import MINT, WOOD, flat, pictures, quad
from .items import ANCHOR, body, picture
from .settings import BACK
from .themed_furniture import FURNITURE
from .themed_items import THINGS

WALL_H = 2.6
SIDE, ABOVE, BELOW = 130, 90, 90      # empty space around the room
MIN_SIZE, MAX_SIZE = 4, 12
# left wall, right wall, what is outside, pattern
WALLS = [((255, 226, 160), MINT, BACK, None), ((255, 206, 196), (255, 170, 178), BACK, None),
         ((206, 226, 255), (150, 190, 246), BACK, None), ((224, 240, 200), (170, 214, 150), BACK, None),
         ((232, 218, 255), (190, 166, 240), BACK, None),
         ((96, 88, 168), (74, 70, 146), (44, 40, 92), "stars"), ((116, 206, 226), (78, 178, 212), (44, 122, 168), "bubbles"),
         ((186, 222, 134), (132, 194, 116), (238, 214, 150), "leaves"), ((156, 124, 192), (126, 96, 168), (72, 52, 104), "moons"),
         ((255, 206, 228), (255, 232, 168), (190, 232, 240), "sprinkles"), ((222, 168, 116), (196, 140, 94), (120, 200, 226), "boards"),
         ((198, 194, 214), (172, 168, 194), (150, 180, 224), "bricks"), ((212, 238, 252), (178, 220, 246), (112, 164, 216), "flakes")]
# kind of floor, its color, a second color
FLOORS = {"wood": ("planks", WOOD, None), "tiles": ("checks", (255, 240, 222), (178, 220, 224)),
          "carpet": ("dots", (236, 196, 226), None), "metal": ("plates", (176, 182, 214), (160, 166, 202)),
          "sand": ("dots", (250, 222, 164), None), "grass": ("dots", (150, 208, 116), None),
          "slabs": ("plates", (148, 130, 176), (134, 116, 162)), "sweets": ("checks", (255, 246, 236), (255, 206, 222)),
          "deck": ("planks", (196, 134, 88), None), "stone": ("plates", (212, 206, 222), (194, 188, 208)),
          "ice": ("plates", (220, 242, 254), (202, 232, 250)), "meadow": ("dots", (176, 216, 124), None),
          "steel": ("plates", (164, 170, 200), (150, 156, 188)), "parquet": ("checks", (236, 182, 124), (220, 162, 106)),
          "pitch": ("plates", (134, 206, 122), (120, 192, 110)), "desert": ("dots", (246, 212, 148), None),
          "forest": ("dots", (124, 182, 116), None), "snow": ("dots", (238, 246, 255), None),
          "asphalt": ("plates", (164, 164, 188), (154, 154, 180)), "red carpet": ("dots", (222, 128, 134), None),
          "tatami": ("plates", (222, 222, 164), (208, 210, 148)), "neon": ("checks", (104, 92, 164), (124, 106, 188)),
          "cave": ("plates", (150, 138, 158), (138, 126, 148)), "autumn": ("dots", (232, 174, 106), None),
          "sky": ("dots", (204, 228, 252), None)}
STEP = .25


class Piece:
    """One piece of furniture in the room."""

    def __init__(self, name, x, z, flip):
        self.name, self.x, self.z, self.flip = name, x, z, bool(flip)
        self.kind = FURNITURE[name]
        w, d = self.kind.w, self.kind.d
        self.x1, self.z1 = x + (d if flip else w), z + (w if flip else d)

    def point(self, x, y, z):
        """From the piece's own measures to the room's."""
        return (self.x + z, y, self.z + x) if self.flip else (self.x + x, y, self.z + z)

    def slots(self):
        return [(kind, self.point(*at)) for kind, places in self.kind.slots.items() for at in places]

    def hits(self, other):
        return (set(self.kind.layers) & set(other.kind.layers) and self.x < other.x1 - .01 and other.x < self.x1 - .01
                and self.z < other.z1 - .01 and other.z < self.z1 - .01)

    def behind(self, other):
        """Must this piece be drawn before the other one?"""
        a, b = LAYER_ORDER[self.kind.layers[0]], LAYER_ORDER[other.kind.layers[0]]
        if a != b:
            return a < b
        return ((self.x1 <= other.x + .01 or self.z1 <= other.z + .01)
                and not (other.x1 <= self.x + .01 or other.z1 <= self.z + .01))


LAYER_ORDER = {"rug": 0, "wall": 1, "floor": 2}


class Room:
    def __init__(self, data):
        self.data = data
        self.shell_key = None
        self.refresh()

    def refresh(self):
        """Call after changing the data."""
        d = self.data
        self.w, self.d = d["w"], d["d"]
        self.ox, self.oy = self.d * 100 + SIDE, int(WALL_H * 122) + ABOVE
        self.size = (self.w + self.d) * 100 + 2 * SIDE, self.oy + (self.w + self.d) * 50 + BELOW
        self.pieces = [Piece(*f) for f in d["furniture"]]
        self.order = []
        rest = list(self.pieces)
        while rest:                              # back to front
            nxt = next((p for p in rest if not any(q.behind(p) for q in rest if q is not p)), rest[0])
            self.order.append(nxt)
            rest.remove(nxt)
        self._spots = None

    @property
    def sky(self):
        return WALLS[self.data["walls"]][2]

    def px(self, x, y, z):
        a, b = iso(x, y, z)
        return self.ox + a, self.oy + b

    def slots(self):
        """Every place for a thing: (kind, piece, number in the piece, position on the picture)."""
        return [(kind, p, n, self.px(*at)) for p in self.pieces for n, (kind, at) in enumerate(p.slots())]

    # ---- furniture ----
    def fits(self, piece, ignore=None):
        return (piece.x >= 0 and piece.z >= 0 and piece.x1 <= self.w + .01 and piece.z1 <= self.d + .01
                and not any(piece.hits(p) for p in self.pieces if p is not ignore))

    def corner(self, p):
        """Where the piece's picture goes."""
        x, y = self.px(p.x, 0, p.z)
        _, _, ox, oy = pictures(p.name, p.flip)
        return int(x - ox), int(y - oy)

    def rect(self, p):
        return pictures(p.name, p.flip)[0].get_rect(topleft=self.corner(p))

    def covers(self, p, x, y):
        """Is there a drawn point of the piece here?"""
        r = self.rect(p)
        return r.collidepoint(x, y) and any(
            im and im.get_at((int(x - r.x), int(y - r.y)))[3] > 128 for im in pictures(p.name, p.flip)[:2])

    # ---- where untidied things can lie ----
    def spots(self):
        """All places on the floor and on furniture where a thing is in plain sight:
        (x, y, room position, the piece it is on or None)."""
        if self._spots is None:
            self._spots = out = []
            solid = [p for p in self.order if "floor" in p.kind.layers or p.name == "mat"]
            for i in range(round((self.w - .6) / STEP) + 1):
                for k in range(round((self.d - .6) / STEP) + 1):
                    x, z = .3 + i * STEP, .3 + k * STEP
                    if any(p.x - .2 < x < p.x1 + .2 and p.z - .2 < z < p.z1 + .2 for p in solid):
                        continue
                    near = [p for p in solid if p.x1 > x and p.z1 > z]
                    self._add(out, (x, 0, z), near, None)
            for n, p in enumerate(self.order):
                near = [q for q in self.order[n + 1:] if q in solid]
                for x0, z0, x1, z1, y in p.kind.tops:
                    for i in range(round((x1 - x0) / .15) + 1):
                        for k in range(round((z1 - z0) / .15) + 1):
                            self._add(out, p.point(x0 + i * .15, y, z0 + k * .15), near, p)
        return self._spots

    def _add(self, out, at, in_front, on):
        x, y = self.px(*at)
        looks = ((x, y - 4), (x - 26, y - 6), (x + 26, y - 6), (x, y - 40), (x - 18, y - 28), (x + 18, y - 28))
        if not any(self.covers(p, *q) for p in in_front for q in looks):
            out.append((x, y, at, on))

    def settle(self, name, x, y, taken, floor=False):
        """The spot (floor: not on furniture) nearest to (x, y) where the thing touches none of the taken rectangles, or None."""
        b = body(name)
        for spot in sorted(self.spots(), key=lambda s: (s[0] - x) ** 2 + (s[1] - y) ** 2):
            if not (floor and spot[3]) and b.move(spot[0], spot[1]).collidelist(taken) < 0:
                return spot
        return None

    def scatter(self, names):
        """Throw the things about the room, never one on top of another."""
        taken, out = [], []
        spots = list(self.spots())
        for name in sorted(names, key=lambda n: -body(n).w * body(n).h):
            random.shuffle(spots)
            spot = next((s for s in spots if body(name).move(s[0], s[1]).collidelist(taken) < 0), None)
            if spot:
                taken.append(body(name).move(spot[0], spot[1]))
                out.append([name, *spot[2]])
        return out

    def problem(self):
        """Why this room cannot be played yet, or None."""
        names = [t[0] for t in self.data["things"]]
        if not names:
            return "Put some things into the room first"
        have = [s[0] for s in self.slots()]
        for kind in {THINGS[n][0] for n in names}:
            extra = sum(THINGS[n][0] == kind for n in names) - have.count(kind)
            if extra > 0:
                homes = " or ".join(k.label.lower() for k in FURNITURE.values() if kind in k.slots)
                return f"No place for {extra} x {kind}: add a {homes}"
        return None

    # ---- picture ----
    def shell(self):
        """The empty room. Painted in blocks to keep the big drawing surfaces small."""
        key = (self.w, self.d, self.data["walls"], self.data["floor"])
        if self.shell_key != key:
            self.shell_key = key
            self._shell = pygame.Surface(self.size)
            for x in range(0, self.size[0], 400):
                for y in range(0, self.size[1], 400):
                    p = Pen(400, 400, self.ox - x, self.oy - y, scale=2)
                    p.surf.fill(self.sky)
                    paint_shell(p, *key)
                    self._shell.blit(p.done(), (x, y))
        return self._shell

    def paint(self, surf, tidied=(), clip=None):
        """The room with its furniture; tidied holds (piece, number, thing name)."""
        surf.set_clip(clip)
        surf.blit(self.shell(), (0, 0))
        for p in self.order:
            at = self.corner(p)
            back, front, _, _ = pictures(p.name, p.flip)
            surf.blit(back, at)
            places = p.slots()
            for _, n, name in sorted((t for t in tidied if t[0] is p), key=lambda t: t[1]):
                x, y = self.px(*places[n][1])
                surf.blit(picture(name, True, p.flip), (x - ANCHOR[0], y - ANCHOR[1]))
            if front:
                surf.blit(front, at)
        surf.set_clip(None)

    def thumb(self, w, h):
        """A small picture for the menu."""
        k = min(w / self.size[0], h / self.size[1])
        s = .5
        p = Pen(*self.size, self.ox, self.oy, scale=s)
        p.surf.fill(self.sky)
        paint_shell(p, self.w, self.d, self.data["walls"], self.data["floor"])
        for q in self.order:
            x, y = self.corner(q)
            for im in pictures(q.name, q.flip)[:2]:
                if im:
                    p.surf.blit(pygame.transform.smoothscale_by(im, s), (x * s, y * s))
        out = pygame.Surface((w, h))
        out.fill(self.sky)
        im = pygame.transform.smoothscale(p.surf, (int(self.size[0] * k), int(self.size[1] * k)))
        out.blit(im, im.get_rect(center=(w // 2, h // 2)))
        return out


def pattern(kind, on, color, length, seed):
    """The wallpaper of the wilder worlds; on(a, y) is a point on the wall."""
    rnd, out = random.Random(seed), []
    if kind == "boards":
        return [([on(0, y), on(length, y)], dark(color, .25), 4) for y in (.5, .85, 1.2, 1.55, 1.9, 2.25)] + [
            ([on(a, y), on(a, y + .35)], dark(color, .25), 4) for y in (.15, .5, .85, 1.2, 1.55, 1.9, 2.25)
            for a in (rnd.uniform(0, 1) + i * 2 for i in range(math.ceil(length / 2)))]
    if kind == "bricks":
        for j in range(8):
            y = .15 + j * .3
            out.append(([on(0, y), on(length, y)], dark(color, .16), 4))
            out += [([on(a, y), on(a, y + .3)], dark(color, .16), 4) for a in (.35 * (j % 2) + i * .7 for i in range(math.ceil(length / .7)))]
        return out
    for i in range(int(length * 2)):
        for j in range(3):
            a, y = i * .5 + rnd.uniform(.05, .45), .4 + j * .75 + rnd.uniform(0, .5)
            x, py = on(a, y)
            r = rnd.uniform(.6, 1.2)
            if kind == "stars":
                out.append((star(x, py, 9 * r), (255, 232, 150) if rnd.random() < .5 else light(color, .7)))
            elif kind == "bubbles":
                out.append((oval(x, py, 11 * r, 12 * r), light(color, .55), 4))
            elif kind == "leaves":
                out.append((oval(x, py, 16 * r, 6 * r, rnd.uniform(0, 180)), light(color, .3) if rnd.random() < .5 else dark(color, .12)))
            elif kind == "moons":
                out += [(oval(x, py, 11 * r, 12 * r), (240, 220, 160)), (oval(x + 5 * r, py - 3 * r, 9 * r, 10 * r), color)]
            elif kind == "sprinkles":
                t = rnd.uniform(0, math.pi)
                out.append(([(x, py), (x + 13 * math.cos(t), py + 13 * math.sin(t))],
                            rnd.choice(((255, 122, 107), (126, 200, 226), (190, 166, 240), WHITE)), 11))
            elif kind == "hearts":
                out.append((heart(x, py, 9 * r), light(color, .45)))
            elif kind == "clouds":
                out += [(oval(x + k * 11 * r, py - (k == 0) * 5 * r, 11 * r, 8 * r), light(color, .7)) for k in (-1, 0, 1)]
            elif kind == "notes":
                out += [(oval(x, py, 6 * r, 5 * r, -20), light(color, .6)), ([(x + 5 * r, py), (x + 5 * r, py - 20 * r), (x + 13 * r, py - 15 * r)], light(color, .6), 5)]
            elif kind == "diamonds":
                out.append(([(x, py - 13 * r), (x + 9 * r, py), (x, py + 13 * r), (x - 9 * r, py)], light(color, .35) if j % 2 else dark(color, .12)))
            elif kind == "flowers":
                out += [(oval(x + 6 * r * math.cos(t), py + 6 * r * math.sin(t), 5 * r, 5 * r), light(color, .65)) for t in (k * math.tau / 5 for k in range(5))]
                out.append((oval(x, py, 3.5 * r, 3.5 * r), (255, 214, 92)))
            elif kind == "flakes":
                out += [([(x - 11 * r * math.cos(t), py - 11 * r * math.sin(t)), (x + 11 * r * math.cos(t), py + 11 * r * math.sin(t))], WHITE, 4)
                        for t in (.5, 1.55, 2.6)]
    return out


@lru_cache(2)
def shell_patterns(w, d, walls, floor):
    """What is drawn on the floor, the left and the right wall. Kept, as a room is painted in many tiles."""
    left, right, _, paper = WALLS[walls]
    rnd = random.Random(4)
    ground = lambda a, b: iso(a, 0, b)
    paint = []
    kind, color, second = list(FLOORS.values())[floor]
    if kind == "planks":
        for i in range(math.ceil(d / .4)):
            z = i * .4
            paint.append((quad(ground, 0, z, w, min(z + .4, d)), mix(color, light(color), rnd.random() * .55)))
            x = rnd.uniform(.4, 1.8)
            while x < w:
                paint.append(([ground(x, z), ground(x, min(z + .4, d))], dark(color, .3), 2))
                x += rnd.uniform(1.4, 2.2)
            paint.append(([ground(0, z), ground(w, z)], dark(color, .3), 2))
    elif kind == "checks":
        paint += [(quad(ground, i * .5, k * .5, i * .5 + .5, k * .5 + .5), second)
                  for i in range(w * 2) for k in range(d * 2) if (i + k) % 2]
    elif kind == "plates":
        paint += [(quad(ground, i, k, i + 1, k + 1), second) for i in range(w) for k in range(d) if (i + k) % 2]
        paint += [([ground(i, 0), ground(i, d)], dark(color, .2), 3) for i in range(1, w)]
        paint += [([ground(0, k), ground(w, k)], dark(color, .2), 3) for k in range(1, d)]
    else:
        paint.append((quad(ground, 0, 0, w, d), color))
        paint += [(flat(ground, i + .25 + (k % 2) * .5, k * .5 + .25, .05, .05), light(color, .6))
                  for i in range(w) for k in range(d * 2)]
    on_left, on_right = (lambda z, y: iso(0, y, z)), (lambda x, y: iso(x, y, 0))
    dots = [(flat(on_left, .3 + i * .4 + (j % 2) * .2, .35 + j * .32, .035, .035), light(left, .6))
            for i in range(int(d * 2.5)) for j in range(7)] if not paper else pattern(paper, on_left, left, d, 1)
    dots += [(quad(on_left, -.2, 0, d, .15), WHITE), ([on_left(0, .15), on_left(d, .15)], dark(left), 2)]
    stripes = [(quad(on_right, i * .4, 0, i * .4 + .2, WALL_H), light(right, .28)) for i in range(int(w * 2.5))
               ] if not paper else pattern(paper, on_right, right, w, 2)
    stripes += [(quad(on_right, 0, 0, w, .15), WHITE), ([on_right(0, .15), on_right(w, .15)], dark(right), 2)]
    return paint, dots, stripes


def paint_shell(p, w, d, walls, floor):
    left, right, *_ = WALLS[walls]
    color = list(FLOORS.values())[floor][1]
    paint, dots, stripes = shell_patterns(w, d, walls, floor)
    p.box(0, -.16, 0, w, 0, d, color, r=10, left=dark(color, .2), right=dark(color, .4), paint=paint)
    p.box(-.14, 0, -.14, 0, WALL_H, d, left, r=8, top=WHITE, right=left, left=light(left), paint=dots)
    p.box(0, 0, -.14, w, WALL_H, 0, right, r=8, top=WHITE, left=right, right=dark(right), paint=stripes)

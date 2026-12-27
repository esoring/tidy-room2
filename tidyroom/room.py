"""The bedroom, painted once at the start, back to front."""
import math
import random

import pygame

from .art import INK, WHITE, Pen, dark, disc, iso, light, mix, oval, rounded, shift, smooth, star
from .items import book, pillow
from .settings import BACK, CORNER, SCREEN_H, SCREEN_W

WALL_H = 2.6
WOOD = (240, 170, 104)
MINT = (134, 214, 196)
CREAM = (255, 226, 160)
BLUE = (92, 146, 240)
BASKET = (.5, 3.55)


def on_left(z, y):      # a point on the left wall
    return iso(0, y, z)


def on_right(x, y):     # a point on the right wall
    return iso(x, y, 0)


def quad(f, a0, b0, a1, b1):
    return [f(a0, b0), f(a1, b0), f(a1, b1), f(a0, b1)]


def flat(f, a, b, ra, rb, start=0, end=360):
    return [f(*q) for q in oval(a, b, ra, rb, 0, start, end)]


def standing(p, painter, *at):
    """Draw one of the things as a fixed part of the room."""
    o = p.o
    dx, dy = iso(*at)
    p.o = (o[0] + dx, o[1] + dy)
    painter(p, True)
    p.o = o


def shell(p):
    rnd = random.Random(4)
    planks = []
    for i in range(10):
        z = i * .4
        planks.append((quad(lambda a, b: iso(a, 0, b), 0, z, 4, z + .4), mix(WOOD, light(WOOD), rnd.random() * .55)))
        for x in (rnd.uniform(.4, 1.8), rnd.uniform(2.2, 3.7)):
            planks.append(([iso(x, 0, z), iso(x, 0, z + .4)], dark(WOOD, .3), 2))
        planks.append(([iso(0, 0, z), iso(4, 0, z)], dark(WOOD, .3), 2))
    p.box(0, -.16, 0, 4, 0, 4, WOOD, r=10, left=dark(WOOD, .2), right=dark(WOOD, .4), paint=planks)

    dots = [(flat(on_left, .3 + i * .4 + (j % 2) * .2, .35 + j * .32, .035, .035), light(CREAM, .6))
            for i in range(10) for j in range(7)]
    p.box(-.14, 0, -.14, 0, WALL_H, 4, CREAM, r=8, top=WHITE, right=CREAM, left=light(CREAM),
          paint=dots + [(quad(on_left, -.2, 0, 4, .15), WHITE), ([on_left(0, .15), on_left(4, .15)], dark(CREAM), 2)])
    stripes = [(quad(on_right, i * .4, 0, i * .4 + .2, WALL_H), light(MINT, .28)) for i in range(10)]
    p.box(0, 0, -.14, 4, WALL_H, 0, MINT, r=8, top=WHITE, left=MINT, right=dark(MINT),
          paint=stripes + [(quad(on_right, 0, 0, 4, .15), WHITE), ([on_right(0, .15), on_right(4, .15)], dark(MINT), 2)])
    p.shape(quad(lambda a, b: iso(a, 0, b), 1.2, 2.2, 2.7, 3.4), (255, 245, 170, 90), line=0)


def window(p):
    sky = (150, 215, 255)
    clouds = [flat(on_left, 1.75 + a, 1.75 + b, r, r) for a, b, r in ((-.16, 0, .1), (0, .06, .14), (.16, 0, .1))]
    p.shape(rounded(quad(on_left, .75, 1.12, 2.15, 2.28), 14), sky,
            [(flat(on_left, 1.05, 2.0, .15, .15), (255, 221, 92))] + [(c, WHITE) for c in clouds]
            + [(flat(on_left, 1.0, 1.05, .6, .35), (128, 205, 120)), (flat(on_left, 1.9, 1.0, .6, .3), (158, 222, 130))])
    for pts in ([on_left(1.45, 1.12), on_left(1.45, 2.28)], [on_left(.75, 1.7), on_left(2.15, 1.7)]):
        p.line(pts, INK, 11)
        p.line(pts, WHITE, 6)
    frame = rounded(quad(on_left, .75, 1.12, 2.15, 2.28), 14)
    p.line(frame + frame[:1], INK, 14)
    p.line(frame + frame[:1], WHITE, 8)
    red = (255, 134, 120)
    for a, b in ((.52, .92), (1.98, 2.38)):
        hem = [on_left(b + (a - b) * i / 12, .98 + .03 * math.cos(i * math.pi / 1.5)) for i in range(13)]
        folds = [([on_left(a + (b - a) * k, 2.4), on_left(a + (b - a) * k, .9)], dark(red, .2), 5) for k in (.33, .7)]
        p.shape([on_left(a, 2.42), on_left(b, 2.42)] + hem, red, folds)
    p.line([on_left(.42, 2.42), on_left(2.48, 2.42)], INK, 11)
    p.line([on_left(.42, 2.42), on_left(2.48, 2.42)], (255, 209, 92), 5)
    p.box(0, 1.03, .68, .14, 1.1, 2.22, WHITE, r=4)


def picture_on_wall(p):
    sky = (255, 244, 214)
    bows = [(flat(on_right, .95, 1.42, r, r, 0, 180), c, 9) for r, c in
            ((.3, (255, 122, 107)), (.23, (255, 200, 61)), (.16, (92, 168, 245)))]
    p.shape(rounded(quad(on_right, .5, 1.22, 1.4, 2.0), 6), WOOD)
    p.shape(quad(on_right, .57, 1.3, 1.33, 1.92), sky,
            bows + [(flat(on_right, .95 + s * .24, 1.4, .13, .08), WHITE) for s in (-1, 1)], line=2)


def shelf(p):
    for x in (2.0, 3.4):
        p.box(x, 1.56, 0, x + .07, 1.72, .22, WOOD, r=3, line=3)
    p.box(1.8, 1.72, 0, 3.7, 1.8, .34, WOOD, r=5)
    standing(p, book((126, 107, 214)), 1.99, 1.8, .16)
    plant(p, 3.42, 1.8, .17, .55, (255, 209, 92))


def plant(p, x, y, z, k, pot):
    cx, cy = iso(x, y, z)
    green = (88, 184, 106)
    for a, n in ((-68, 88), (64, 90), (-38, 112), (36, 116), (-10, 126), (14, 96)):
        t = math.radians(a)
        d = (math.sin(t), -math.cos(t))
        side = (-d[1], d[0])
        base = (cx, cy - 50 * k)
        at = lambda u, w: (base[0] + (d[0] * n * u + side[0] * w) * k, base[1] + (d[1] * n * u + side[1] * w + abs(a) * u * u * .4) * k)
        leaf = smooth([at(0, -5), at(.45, -17), at(1, 0), at(.45, 17), at(0, 5)])
        c = green if a % 4 else light(green, .25)
        p.soft(leaf, c, 4 * k, 3 * k, [([at(0, 0), at(.8, 0)], dark(c), 2)], line=3)
    r = 31 * k
    p.soft([(cx - r, cy - 50 * k)] + oval(cx, cy - 8 * k, r * .75, 11 * k, 0, 180, 0) + [(cx + r, cy - 50 * k)], pot, 8 * k, 0)
    p.soft(rounded([(cx - r * 1.15, cy - 58 * k), (cx + r * 1.15, cy - 58 * k),
                    (cx + r * 1.15, cy - 42 * k), (cx - r * 1.15, cy - 42 * k)], 6 * k), pot, 6 * k, 3 * k)
    for s in (-1, 1):       # a happy pot
        p.shape(oval(cx + s * 9 * k, cy - 27 * k, 2.6 * k + .6, 3.6 * k + .6), INK, line=0)
    p.line(oval(cx, cy - 23 * k, 5 * k, 4 * k, 0, 10, 170), INK, 2)


def bed(p):
    p.shadow([iso(*q) for q in ((1.8, 0, .1), (1.75, 0, 2.0), (3.35, 0, 2.0), (3.5, 0, .1))], 50)
    p.box(1.84, 0, 0, 3.36, 1.12, .13, WOOD, r=22)
    for x, z in ((1.88, 1.7), (3.18, 1.7), (3.18, .2)):
        p.box(x, 0, z, x + .14, .16, z + .14, dark(WOOD, .15), r=3)
    p.box(1.86, .13, .13, 3.34, .4, 1.86, WOOD, r=8)
    p.box(1.9, .38, .14, 3.3, .58, 1.82, WHITE, r=12)
    standing(p, pillow(WHITE), 2.25, .6, .36)
    spots = [(star(*iso(x, .7, z), 9, 1.5), light(BLUE, .6)) for x, z in
             ((2.1, .95), (2.65, .85), (3.15, 1.0), (2.35, 1.3), (2.9, 1.35), (2.1, 1.65), (2.65, 1.7), (3.2, 1.7))]
    p.box(1.83, .3, .66, 3.37, .7, 1.92, BLUE, r=20, paint=spots)
    p.box(1.83, .44, .6, 3.37, .72, .8, (255, 214, 224), r=12)


def desk(p):
    p.shadow([iso(*q) for q in ((0, 0, .85), (.85, 0, .85), (.85, 0, 2.3), (0, 0, 2.3))], 45)
    leg = dark(WOOD, .12)
    for x, z in ((.05, 2.05), (.6, .85), (.6, 2.05)):
        p.box(x, 0, z, x + .1, .72, z + .1, leg, r=3)
    knob = iso(.72, .6, 1.2)
    p.box(.1, .5, .9, .72, .72, 1.5, WHITE, r=5, right=mix(WHITE, (190, 170, 200), .3),
          paint=[(oval(*knob, 5, 6), (255, 160, 90))])
    p.box(0, .71, .8, .76, .8, 2.2, WOOD, r=7)
    cx, cy = iso(.3, .8, 1.02)                     # lamp
    p.shape(oval(cx, cy, 19, 9), (255, 122, 107))
    p.line([(cx, cy - 3), (cx, cy - 46)], INK, 8)
    p.line([(cx, cy - 3), (cx, cy - 46)], (255, 209, 92), 3)
    p.soft(rounded([(cx - 14, cy - 82), (cx + 14, cy - 82), (cx + 29, cy - 42), (cx - 29, cy - 42)], 7), (255, 236, 150), 8, 2)


def stool(p):
    x, z = 1.15, 1.75
    p.shadow(shift(disc(x, 0, z, .24), 6, 4))
    cx, cy = iso(x, .42, z)
    for dx, dy in ((0, 40), (-20, 49), (20, 49)):
        p.line([(cx + dx * .8, cy), (cx + dx, cy + dy)], INK, 13)
        p.line([(cx + dx * .8, cy), (cx + dx, cy + dy)], WOOD, 6)
    p.soft(rounded([(cx - 34, cy - 9), (cx + 34, cy - 9), (cx + 34, cy + 10), (cx, cy + 22), (cx - 34, cy + 10)], 12), (255, 122, 107), 6, 3)
    p.shape(oval(cx, cy - 6, 34, 17), light((255, 122, 107), .3))


def rug(p):
    x, z = 2.55, 2.95
    for r, c in ((.86, (126, 107, 214)), (.74, WHITE), (.6, (255, 170, 190)), (.38, WHITE), (.24, (255, 209, 92))):
        p.shape(disc(x, .02, z, r), c, line=4 if r > .8 else 0)


CRATE = (.12, 0, 2.42, .95, .42, 3.05)
CRATE_COLOR = (255, 200, 61)


def crate_back(p):
    x0, y0, z0, x1, y1, z1 = CRATE
    p.shadow([iso(*q) for q in ((x0, 0, z0), (x1 + .08, 0, z0), (x1 + .08, 0, z1 + .1), (x0, 0, z1 + .1))], 50)
    inner = [iso(x0 + .07, y1, z0 + .07), iso(x1 - .07, y1, z0 + .07), iso(x1 - .07, y1, z1 - .07), iso(x0 + .07, y1, z1 - .07)]
    p.box(*CRATE, CRATE_COLOR, r=6, paint=[(inner, (150, 92, 70))])


def crate_front(p):
    x0, y0, z0, x1, y1, z1 = CRATE
    t = .07
    face = [iso(x0, y1, z1), iso(x0 + t, y1, z1 - t), iso(x1 - t, y1, z1 - t), iso(x1 - t, y1, z0 + t), iso(x1, y1, z0),
            iso(x1, y0, z0), iso(x1, y0, z1), iso(x0, y0, z1)]
    right = [iso(x1, y1, z0), iso(x1, y1, z1), iso(x1, y0, z1), iso(x1, y0, z0)]
    rim = [iso(x0, y1, z1), iso(x1, y1, z1), iso(x1, y1, z0)]
    sx, sy = iso(x1, .21, (z0 + z1) / 2)
    p.shape(rounded(face, 5), light(CRATE_COLOR), [
        ([rim[0], rim[1], iso(x1, y0, z1), iso(x0, y0, z1)], CRATE_COLOR), (right, dark(CRATE_COLOR)),
        (star(sx, sy, 15), WHITE), (rim, dark(CRATE_COLOR, .4), 2), ([rim[1], iso(x1, y0, z1)], dark(CRATE_COLOR, .4), 2)])


def basket_back(p):
    x, z = BASKET
    p.shadow(shift(disc(x, 0, z, .32), 8, 4))
    p.shape(disc(x, .5, z, .36), (150, 92, 70))


def basket_front(p):
    x, z = BASKET
    c = (226, 160, 92)
    tx, ty = iso(x, .5, z)
    bx, by = iso(x, 0, z)
    body = oval(tx, ty, 51, 25, 0, 180, 0) + oval(bx, by - 4, 40, 20, 0, 0, 180)
    weave = [(oval(tx, ty + 14 + i * 13, 52 - i * 2.4, 25, 0, 180, 0), dark(c, .3 if i % 2 else .16), 3) for i in range(5)]
    weave += [([(tx + k * 51, ty), (bx + k * 40, by + 20)], dark(c, .2), 2) for k in (-.75, -.5, -.25, 0, .25, .5, .75)]
    p.soft(body, c, 12, 0, weave)
    p.line(oval(tx, ty, 51, 25, 0, 180, 0), INK, 14)
    p.line(oval(tx, ty, 51, 25, 0, 180, 0), light(c), 8)


def paint_room():
    """Two pictures: the room, and the fronts that hide what lies inside the crate and the basket."""
    p = Pen(SCREEN_W, SCREEN_H, *CORNER)
    p.surf.fill(BACK)
    for x, y, r in ((130, 640, 210), (1090, 690, 240), (1080, 120, 130), (120, 170, 110)):
        p.shape(shift(oval(x, y, r, r), -CORNER[0], -CORNER[1]), light(BACK, .25), line=0)
    for part in (shell, window, picture_on_wall, shelf, rug):
        part(p)
    plant(p, 1.3, 0, .42, .95, (255, 122, 107))
    for part in (bed, desk, stool, crate_back, basket_back):
        part(p)
    room = p.done().convert()
    p = Pen(SCREEN_W, SCREEN_H, *CORNER)
    crate_front(p)
    basket_front(p)
    front = p.done()
    return room, front

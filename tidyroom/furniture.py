"""The furniture: how each piece looks, where it can stand and what belongs in it.

Every painter draws a piece whose back corner is at (0, 0, 0), with its back to the right wall (z = 0).
Turning a piece mirrors the drawing, which puts its back to the left wall.
"""
import math
from collections import namedtuple
from functools import lru_cache

from .art import INK, WHITE, Pen, dark, disc, iso, light, oval, rounded, shift, smooth, star
from .items import THINGS

WOOD = (240, 170, 104)
MINT = (120, 205, 190)
BLUE = (92, 146, 240)
RED = (255, 122, 107)
YELLOW = (255, 200, 61)
PURPLE = (126, 107, 214)
INSIDE = (150, 92, 70)


def on_wall(x, y):
    return iso(x, y, 0)


def quad(f, a0, b0, a1, b1):
    return [f(a0, b0), f(a1, b0), f(a1, b1), f(a0, b1)]


def flat(f, a, b, ra, rb, start=0, end=360):
    return [f(*q) for q in oval(a, b, ra, rb, 0, start, end)]


def front(z):
    """Points on an upright face that looks down-left, z units from the back."""
    return lambda x, y: iso(x, y, z)


def standing(p, thing, *at):
    """Draw one of the things as a fixed part of a piece."""
    p.at = iso(*at)
    THINGS[thing][1](p, True)
    p.at = (0, 0)


def floor_shadow(p, w, d, alpha=50):
    p.shadow([iso(*q) for q in ((-.04, 0, 0), (w + .1, 0, 0), (w + .1, 0, d + .1), (-.04, 0, d + .1))], alpha)


def legs(p, w, d, h, color=dark(WOOD, .12)):
    for x, z in ((.05, d - .15), (w - .15, .05), (w - .15, d - .15)):
        p.box(x, 0, z, x + .1, h, z + .1, color, r=3)


# ---------------------------------------------------------------- on the wall
def window(p):
    sky = (150, 215, 255)
    clouds = [flat(on_wall, .62 + a, 1.75 + b, r, r) for a, b, r in ((-.16, 0, .1), (0, .06, .14), (.16, 0, .1))]
    frame = rounded(quad(on_wall, .25, 1.12, 1.65, 2.28), 14)
    p.shape(frame, sky, [(flat(on_wall, 1.32, 2.0, .15, .15), (255, 221, 92))] + [(c, WHITE) for c in clouds]
            + [(flat(on_wall, 1.4, 1.05, .6, .35), (128, 205, 120)), (flat(on_wall, .5, 1.0, .6, .3), (158, 222, 130))])
    for pts in ([on_wall(.95, 1.12), on_wall(.95, 2.28)], [on_wall(.25, 1.7), on_wall(1.65, 1.7)]):
        p.line(pts, INK, 11)
        p.line(pts, WHITE, 6)
    p.line(frame + frame[:1], INK, 14)
    p.line(frame + frame[:1], WHITE, 8)
    red = (255, 134, 120)
    for a, b in ((.05, .42), (1.48, 1.85)):
        hem = [on_wall(b + (a - b) * i / 12, .98 + .02 * math.cos(i * math.pi / 1.5)) for i in range(13)]
        folds = [([on_wall(a + (b - a) * k, 2.4), on_wall(a + (b - a) * k, .9)], dark(red, .2), 5) for k in (.33, .7)]
        p.shape([on_wall(a, 2.42), on_wall(b, 2.42)] + hem, red, folds)
    p.line([on_wall(0, 2.42), on_wall(1.9, 2.42)], INK, 11)
    p.line([on_wall(0, 2.42), on_wall(1.9, 2.42)], (255, 209, 92), 5)
    p.box(.2, 1.03, 0, 1.7, 1.1, .14, WHITE, r=4)


def rainbow(p):
    bows = [(flat(on_wall, .47, 1.42, r, r, 0, 180), c, 9) for r, c in ((.3, RED), (.23, YELLOW), (.16, (92, 168, 245)))]
    p.shape(rounded(quad(on_wall, .02, 1.22, .92, 2.0), 6), WOOD)
    p.shape(quad(on_wall, .09, 1.3, .85, 1.92), (255, 244, 214),
            bows + [(flat(on_wall, .47 + s * .24, 1.4, .13, .08), WHITE) for s in (-1, 1)], line=2)


def shelf(p):
    for x in (.2, 1.6):
        p.box(x, 1.56, 0, x + .07, 1.72, .22, WOOD, r=3, line=3)
    p.box(0, 1.72, 0, 1.9, 1.8, .34, WOOD, r=5)
    standing(p, "green book", .19, 1.8, .16)
    plant(p, 1.62, 1.8, .17, .55, (255, 209, 92))


# ---------------------------------------------------------------- on the floor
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
    floor_shadow(p, 1.54, 1.92)
    p.box(.01, 0, 0, 1.53, 1.12, .13, WOOD, r=22)
    for x, z in ((.05, 1.7), (1.35, 1.7), (1.35, .2)):
        p.box(x, 0, z, x + .14, .16, z + .14, dark(WOOD, .15), r=3)
    p.box(.03, .13, .13, 1.51, .4, 1.86, WOOD, r=8)
    p.box(.07, .38, .14, 1.47, .58, 1.82, WHITE, r=12)
    p.at = iso(.42, .6, .36)
    THINGS["pink pillow"][1](p, True)
    p.at = (0, 0)
    spots = [(star(*iso(x, .7, z), 9, 1.5), light(BLUE, .6)) for x, z in
             ((.27, .95), (.82, .85), (1.32, 1.0), (.52, 1.3), (1.07, 1.35), (.27, 1.65), (.82, 1.7), (1.37, 1.7))]
    p.box(0, .3, .66, 1.54, .7, 1.92, BLUE, r=20, paint=spots)
    p.box(0, .44, .6, 1.54, .72, .8, (255, 214, 224), r=12)


def sofa(p):
    c = (104, 178, 214)
    floor_shadow(p, 2.4, .95)
    p.box(.1, .1, 0, 2.3, 1.0, .3, c, r=20)
    p.box(0, 0, .08, .28, .64, .95, c, r=16)
    p.box(.26, .05, .25, 2.14, .42, .93, light(c, .15), r=12,
          paint=[([iso(1.2, .42, .25), iso(1.2, .42, .93), iso(1.2, .05, .93)], dark(c, .35), 3)])
    p.box(2.12, 0, .08, 2.4, .64, .95, c, r=16)


def desk(p):
    floor_shadow(p, 1.4, .76, 45)
    legs(p, 1.4, .76, .72)
    p.box(.15, .5, .1, .75, .72, .72, WHITE, r=5, paint=[(oval(*iso(.45, .6, .72), 6, 5), (255, 160, 90))])
    p.box(0, .71, 0, 1.4, .8, .78, WOOD, r=7)
    lamp_on(p, *iso(.22, .8, .3), 82, 14, 29)


def lamp_on(p, cx, cy, h, top, bottom):
    p.shape(oval(cx, cy, 19, 9), RED)
    p.line([(cx, cy - 3), (cx, cy - h + 36)], INK, 8)
    p.line([(cx, cy - 3), (cx, cy - h + 36)], (255, 209, 92), 3)
    p.soft(rounded([(cx - top, cy - h), (cx + top, cy - h), (cx + bottom, cy - h + 40), (cx - bottom, cy - h + 40)], 7),
           (255, 236, 150), 8, 2)


def lamp(p):
    p.shadow(shift(disc(.25, 0, .25, .2), 6, 4))
    lamp_on(p, *iso(.25, 0, .25), 196, 20, 38)


def table(p):
    floor_shadow(p, 1.7, 1.1, 45)
    legs(p, 1.7, 1.1, .64, dark(WOOD, .2))
    p.box(0, .62, 0, 1.7, .71, 1.1, WOOD, r=9)
    cx, cy = iso(.75, .71, .5)
    p.shadow(oval(cx + 5, cy + 2, 40, 18))
    p.shape(oval(cx, cy - 24, 48, 21), dark(MINT, .45))


def table_front(p):
    cx, cy = iso(.75, .71, .5)
    p.soft(oval(cx, cy - 24, 48, 21, 0, 180, 0) + oval(cx, cy, 24, 10, 0, 0, 180), MINT, 10, 0)
    p.line(oval(cx, cy - 24, 48, 21, 0, 180, 0), light(MINT, .5), 3)


def counter(p):
    floor_shadow(p, 2.3, .75)
    face, doors = front(.72), []
    for i in range(3):
        x = .12 + i * .72
        doors += [(rounded(quad(face, x, .14, x + .62, .74), 6), light(MINT, .35)),
                  (oval(*face(x + .52, .6), 5, 5), YELLOW)]
    p.box(.03, 0, .03, 2.27, .84, .72, MINT, r=6, paint=doors)
    sink = [iso(x, .92, z) for x, z in ((.55, .16), (1.15, .16), (1.15, .56), (.55, .56))]
    p.box(0, .83, 0, 2.3, .92, .77, WHITE, r=6, top=(255, 238, 214), paint=[(rounded(sink, 8), (170, 196, 214))])
    x, y = iso(.85, .92, .1)
    tap = [(x, y), (x, y - 34)] + oval(x - 9, y - 34, 9, 9, 0, 0, -180) + [(x - 18, y - 26)]
    p.line(tap, INK, 12)
    p.line(tap, (214, 224, 236), 6)
    p.box(1.3, .92, .1, 2.1, .97, .62, light(WOOD, .3), r=4, line=3)


def fridge(p):
    c = (255, 150, 140)
    floor_shadow(p, .85, .8)
    face = front(.8)
    p.box(0, .04, 0, .85, 1.95, .8, c, r=16, paint=[([face(0, 1.3), face(.85, 1.3), iso(.85, 1.3, 0)], dark(c, .4), 4)])
    for a, b in ((.75, 1.15), (1.42, 1.72)):
        p.line([face(.12, a), face(.12, b)], INK, 11)
        p.line([face(.12, a), face(.12, b)], WHITE, 5)
    p.shape(star(*face(.55, 1.6), 11), YELLOW, line=3)
    p.shape(quad(face, .4, .8, .7, 1.12), WHITE, [([face(.45, .9), face(.55, 1.02), face(.65, .88)], PURPLE, 3)], line=3)


def bookcase(p):
    floor_shadow(p, 1.5, .42)
    face = front(.42)
    holes = [(quad(face, .08, y, 1.42, y + .5), INSIDE) for y in (.1, .66, 1.22)]
    shade = [(quad(face, .08, y + .4, 1.42, y + .5), dark(INSIDE, .4)) for y in (.1, .66, 1.22)]
    p.box(0, 0, 0, 1.5, 1.8, .42, WOOD, r=6, paint=holes + shade)
    for y, name in ((.1, "blue book"), (.66, "red book"), (1.22, "green book")):
        standing(p, name, .2, y, .26)


def tv(p):
    c = (96, 84, 130)
    floor_shadow(p, 1.6, .45)
    p.box(0, 0, 0, 1.6, .42, .45, WOOD, r=6, paint=[
        (rounded(quad(front(.45), .1 + i * .72, .08, .74 + i * .72, .34), 5), light(WOOD, .4)) for i in (0, 1)])
    p.box(.7, .42, .15, .9, .5, .3, c, r=2)
    face = front(.28)
    p.box(.12, .5, .16, 1.48, 1.28, .28, c, r=10, paint=[(rounded(quad(face, .19, .57, 1.41, 1.21), 8), (150, 215, 255)),
          (flat(face, .8, .5, .6, .3), (128, 205, 120)), (flat(face, 1.15, 1.0, .1, .1), (255, 221, 92))])


def bathtub(p):
    c, water = (255, 246, 240), (140, 214, 250)
    floor_shadow(p, 1.9, 1.0)
    inner = rounded([iso(x, .58, z) for x, z in ((.13, .13), (1.77, .13), (1.77, .87), (.13, .87))], 22)
    p.box(0, 0, 0, 1.9, .58, 1.0, c, r=24, left=(255, 176, 190), right=dark((255, 176, 190)), paint=[
        (inner, water), (inner + inner[:1], dark(water, .4), 3)])
    for x, z, r in ((.3, .4, 9), (.42, .7, 12), (1.05, .25, 8), (1.6, .3, 11), (1.62, .6, 7)):
        cx, cy = iso(x, .58, z)
        p.shape(oval(cx, cy, r, r * .8), WHITE, line=2)
    x, y = iso(.1, .58, .5)
    p.line([(x, y), (x, y - 26), (x + 17, y - 20)], INK, 13)
    p.line([(x, y), (x, y - 26), (x + 17, y - 20)], YELLOW, 7)


def stool(p):
    p.shadow(shift(disc(.25, 0, .25, .24), 6, 4))
    cx, cy = iso(.25, .42, .25)
    for dx, dy in ((0, 40), (-20, 49), (20, 49)):
        p.line([(cx + dx * .8, cy), (cx + dx, cy + dy)], INK, 13)
        p.line([(cx + dx * .8, cy), (cx + dx, cy + dy)], WOOD, 6)
    p.soft(rounded([(cx - 34, cy - 9), (cx + 34, cy - 9), (cx + 34, cy + 10), (cx, cy + 22), (cx - 34, cy + 10)], 12), RED, 6, 3)
    p.shape(oval(cx, cy - 6, 34, 17), light(RED, .3))


def big_plant(p):
    p.shadow(shift(disc(.28, 0, .28, .22), 6, 4))
    plant(p, .28, 0, .28, .95, RED)


def rug(p):
    for r, c in ((.95, PURPLE), (.82, WHITE), (.66, (255, 170, 190)), (.42, WHITE), (.26, (255, 209, 92))):
        p.shape(disc(.95, 0, .95, r), c, line=4 if r > .9 else 0)


def mat(p):
    c = (104, 190, 116)
    stripes = [([iso(x, .04, 0), iso(x, .04, .7)], light(c, .5), 7) for x in (.12, .24, 1.06, 1.18)]
    p.box(0, 0, 0, 1.3, .04, .7, c, r=8, top=c, paint=stripes)


def crate(p):
    floor_shadow(p, .95, .7)
    inner = [iso(x, .42, z) for x, z in ((.07, .07), (.88, .07), (.88, .63), (.07, .63))]
    p.box(0, 0, 0, .95, .42, .7, YELLOW, r=6, paint=[(inner, INSIDE)])


def crate_front(p):
    w, h, d, t = .95, .42, .7, .07
    face = [iso(0, h, d), iso(t, h, d - t), iso(w - t, h, d - t), iso(w - t, h, t), iso(w, h, 0),
            iso(w, 0, 0), iso(w, 0, d), iso(0, 0, d)]
    left = [iso(0, h, d), iso(w, h, d), iso(w, 0, d), iso(0, 0, d)]
    right = [iso(w, h, 0), iso(w, h, d), iso(w, 0, d), iso(w, 0, 0)]
    a, b = (YELLOW, dark(YELLOW)) if p.f > 0 else (dark(YELLOW), YELLOW)
    edge = dark(YELLOW, .4)
    p.shape(rounded(face, 5), light(YELLOW), [
        (left, a), (right, b), (star(*iso(w / 2, .21, d), 15), WHITE), (star(*iso(w, .21, d / 2), 13), WHITE),
        ([left[0], left[1], right[0]], edge, 2), ([left[1], left[2]], edge, 2)])


def basket(p):
    p.shadow(shift(disc(.37, 0, .37, .32), 8, 4))
    p.shape(disc(.37, .5, .37, .36), INSIDE)


def basket_front(p):
    c = (226, 160, 92)
    tx, ty = iso(.37, .5, .37)
    bx, by = iso(.37, 0, .37)
    body = oval(tx, ty, 51, 25, 0, 180, 0) + oval(bx, by - 4, 40, 20, 0, 0, 180)
    weave = [(oval(tx, ty + 14 + i * 13, 52 - i * 2.4, 25, 0, 180, 0), dark(c, .3 if i % 2 else .16), 3) for i in range(5)]
    weave += [([(tx + k * 51, ty), (bx + k * 40, by + 20)], dark(c, .2), 2) for k in (-.75, -.5, -.25, 0, .25, .5, .75)]
    p.soft(body, c, 12, 0, weave)
    p.line(oval(tx, ty, 51, 25, 0, 180, 0), INK, 14)
    p.line(oval(tx, ty, 51, 25, 0, 180, 0), light(c), 8)


# w along the wall, d away from it, h up; layers: what it may not overlap with
# slots: places by kind; tops: (x0, z0, x1, z1, height) where untidied things can lie
Kind = namedtuple("Kind", "label w d h layers paint front slots tops")


def _kind(label, w, d, h, paint, layers="floor", front=None, slots=None, tops=()):
    return Kind(label, w, d, h, layers.split(), paint, front, slots or {}, tops)


FURNITURE = {
    "bed": _kind("Bed", 1.54, 1.92, 1.15, bed, slots={"teddy": [(.77, .7, 1.05)], "pillow": [(1.12, .6, .36)]},
                 tops=[(.25, 1.1, 1.3, 1.7, .7)]),
    "sofa": _kind("Sofa", 2.4, .95, 1.05, sofa, slots={"pillow": [(.62, .5, .5), (1.8, .5, .5)], "teddy": [(1.2, .42, .55)]},
                  tops=[(.5, .55, 1.9, .75, .42)]),
    "desk": _kind("Desk", 1.4, .78, 1.5, desk, slots={"mug": [(1.15, .8, .45)]}, tops=[(.55, .3, 1.2, .5, .8)]),
    "table": _kind("Table", 1.7, 1.1, 1.1, table, front=table_front,
                   slots={"fruit": [(.62, .85, .42), (.86, .85, .38), (.8, .83, .6)], "mug": [(1.45, .71, .75)]},
                   tops=[(.2, .8, 1.5, .95, .71)]),
    "counter": _kind("Kitchen counter", 2.3, .77, 1.3, counter,
                     slots={"plate": [(1.42, .95, .36), (1.6, .95, .36), (1.78, .95, .36)], "mug": [(.25, .92, .4), (2.05, .95, .4)]}),
    "fridge": _kind("Fridge", .85, .8, 2.0, fridge, "floor wall"),
    "bookcase": _kind("Bookcase", 1.5, .42, 1.85, bookcase, "floor wall",
                      slots={"book": [(x, y, .26) for y in (.1, .66, 1.22) for x in (.36, .5, .64)]}),
    "tv": _kind("TV", 1.6, .45, 1.35, tv),
    "crate": _kind("Toy crate", .95, .7, .9, crate, front=crate_front,
                   slots={"toy": [(.27, .3, .22), (.56, .3, .2), (.4, .24, .42), (.7, .24, .42)]}),
    "basket": _kind("Laundry basket", .74, .74, .9, basket, front=basket_front,
                    slots={"laundry": [(.37, .47, .27), (.23, .5, .43), (.53, .5, .4), (.38, .56, .42)]}),
    "mat": _kind("Shoe mat", 1.3, .7, .3, mat, slots={"shoes": [(.42, .04, .35), (.88, .04, .35)]}),
    "bathtub": _kind("Bathtub", 1.9, 1.0, 1.1, bathtub, slots={"duck": [(.72, .56, .5), (1.32, .56, .55)]}),
    "stool": _kind("Stool", .5, .5, .5, stool, tops=[(.25, .25, .25, .25, .46)]),
    "lamp": _kind("Lamp", .5, .5, 1.7, lamp),
    "plant": _kind("Plant", .56, .56, 1.6, big_plant),
    "shelf": _kind("Shelf", 1.9, .34, 2.5, shelf, "wall", slots={"book": [(.32 + i * .13, 1.8, .16) for i in range(5)]}),
    "window": _kind("Window", 1.9, .14, 2.5, window, "wall"),
    "picture": _kind("Rainbow picture", .95, .06, 2.1, rainbow, "wall"),
    "rug": _kind("Rug", 1.9, 1.9, .1, rug, "rug"),
}


@lru_cache(None)
def pictures(name, flip):
    """(back, front or None, x, y): the piece's pictures and where its back corner is on them."""
    k = FURNITURE[name]
    a, b = (k.w, k.d) if flip else (k.d, k.w)       # how far it reaches to the left and to the right
    ox, oy = int(a * 100) + 40, int(k.h * 122) + 40
    out = []
    for paint in (k.paint, k.front):
        if paint:
            p = Pen(ox + int(b * 100) + 40, oy + int((k.w + k.d) * 50) + 30, ox, oy, flip)
            paint(p)
            out.append(p.done())
        else:
            out.append(None)
    return (*out, ox, oy)

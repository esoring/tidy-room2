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


def crate(p, c=YELLOW, w=.95, d=.7, inside=INSIDE):
    floor_shadow(p, w, d)
    a, b = round(w - .07, 2), round(d - .07, 2)
    inner = [iso(x, .42, z) for x, z in ((.07, .07), (a, .07), (a, b), (.07, b))]
    p.box(0, 0, 0, w, .42, d, c, r=6, paint=[(inner, inside)])


def crate_front(p, c=YELLOW, w=.95, d=.7, mark=WHITE):
    h, t = .42, .07
    face = [iso(0, h, d), iso(t, h, d - t), iso(w - t, h, d - t), iso(w - t, h, t), iso(w, h, 0),
            iso(w, 0, 0), iso(w, 0, d), iso(0, 0, d)]
    left = [iso(0, h, d), iso(w, h, d), iso(w, 0, d), iso(0, 0, d)]
    right = [iso(w, h, 0), iso(w, h, d), iso(w, 0, d), iso(w, 0, 0)]
    a, b = (c, dark(c)) if p.f > 0 else (dark(c), c)
    edge = dark(c, .4)
    p.shape(rounded(face, 5), light(c), [
        (left, a), (right, b), (star(*iso(w / 2, .21, d), 15), mark), (star(*iso(w, .21, d / 2), 13), mark),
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


# ---------------------------------------------------------------- the wilder worlds
GOLD = (255, 206, 70)
STONE = (184, 180, 204)
METAL = (170, 180, 214)
ICE = (206, 238, 252)
SKY = (150, 215, 255)


def dome(cx, cy, rx, up, down):
    """A round top on an oval base."""
    return oval(cx, cy, rx, up, 0, 180, 360) + oval(cx, cy, rx, down, 0, 0, 180)


def tub(p, r, h, inside):
    p.shadow(shift(disc(r, 0, r, r * .9), 8, 4))
    p.shape(disc(r, h, r, r), inside)


def tub_front(p, r, h, color, narrow=.8, paint=(), rim=None):
    tx, ty = iso(r, h, r)
    bx, by = iso(r, 0, r)
    a, b = r * 141, r * 71
    p.soft(oval(tx, ty, a, b, 0, 180, 0) + oval(bx, by - 4, a * narrow, b * narrow, 0, 0, 180), color, 12, 0, paint)
    lip = oval(tx, ty, a, b, 0, 180, 0)
    p.line(lip, INK, 13)
    p.line(lip, rim or light(color), 7)


def bands(r, h, color, *heights):
    """Hoops around a tub."""
    return [(oval(*iso(r, h * k, r), r * 141, r * 71, 0, 180, 0), color, 6) for k in heights]


def rack(color):
    """A plain shelf on the wall."""
    def paint(p):
        for x in (.2, 1.6):
            p.box(x, 1.56, 0, x + .07, 1.72, .22, color, r=3, line=3)
        p.box(0, 1.72, 0, 1.9, 1.8, .34, color, r=5)
    return paint


def porthole(p):
    p.shape(flat(on_wall, .6, 1.7, .56, .56), GOLD)
    stars = [(star(*on_wall(x, y), r), WHITE) for x, y, r in ((.4, 1.95, 7), (.85, 1.9, 5), (.38, 1.5, 5), (.9, 1.5, 8))]
    p.shape(flat(on_wall, .6, 1.7, .43, .43), (44, 48, 104), stars + [
        (flat(on_wall, .66, 1.66, .2, .2), (255, 150, 120)), (flat(on_wall, .6, 1.72, .07, .07), (255, 190, 150))])
    for i in range(8):
        a = i * math.tau / 8
        p.shape(oval(*on_wall(.6 + .5 * math.cos(a), 1.7 + .5 * math.sin(a)), 3, 3), INK, line=0)


# ---- space
def ufo(p):
    cx, cy = iso(.85, .36, .85)
    p.shadow(oval(cx + 6, cy + 46, 88, 40))
    for dx, dy in ((-62, 36), (62, 36), (0, 62)):
        p.line([(cx + dx * .6, cy + 6), (cx + dx, cy + dy)], INK, 13)
        p.line([(cx + dx * .6, cy + 6), (cx + dx, cy + dy)], METAL, 6)
        p.shape(oval(cx + dx, cy + dy, 13, 7), METAL)
    p.soft(oval(cx, cy + 12, 72, 38), PURPLE, 8, 6)
    p.soft(oval(cx, cy, 118, 50), METAL, 6, 9)
    for i in range(9):
        a = math.radians(8 + i * 20.5)
        p.shape(oval(cx + 103 * math.cos(a), cy + 1 + 41 * math.sin(a), 7, 6), (YELLOW, RED, MINT)[i % 3], line=3)
    p.shape(oval(cx, cy - 9, 82, 32), light(METAL, .5), [(oval(cx, cy - 4, 70, 26), PURPLE)])


def launch_pad(p):
    floor_shadow(p, 1.6, .8)
    face = front(.8)
    stripes = [([face(x, 0), face(x + .1, 0), face(x + .22, .24), face(x + .12, .24)], GOLD) for x in (i * .2 - .1 for i in range(9))]
    rings = [(disc(x, .24, .4, .2), RED) for x in (.32, .8, 1.28)] + [(disc(x, .24, .4, .14), WHITE) for x in (.32, .8, 1.28)]
    p.box(0, 0, 0, 1.6, .24, .8, METAL, r=8, left=(84, 84, 120), paint=stripes + rings)


def console(p):
    c = (92, 104, 176)
    floor_shadow(p, 1.5, .7)
    p.box(0, 0, 0, 1.5, .68, .7, c, r=8, paint=[(rounded(quad(front(.7), .15, .1, 1.35, .5), 8), dark(c, .2))])
    p.box(0, .68, 0, 1.5, 1.2, .14, METAL, r=8)
    face = front(.14)
    p.shape(rounded(quad(face, .1, .76, .72, 1.12), 6), (60, 72, 120),
            [([face(.12, .9), face(.25, .9), face(.32, 1.05), face(.42, .8), face(.5, .92), face(.7, .92)], (140, 240, 160), 4)], line=3)
    p.shape(rounded(quad(face, .82, .76, 1.4, 1.12), 6), (60, 72, 120), [(flat(face, 1.1, .92, .11, .11), (255, 160, 90)),
            ([face(.9, .86), face(1.32, 1.0)], WHITE, 3)], line=3)
    for i, col in enumerate((RED, YELLOW, MINT, RED)):
        p.soft(oval(*iso(.24 + i * .16, .7, .56), 7, 5), col, 1, 2, line=3)


# ---- under water
def coral_branch(p, x, y, a, n, color, w=11):
    """A small tree of thick lines: all ink first, then the color."""
    lines = []

    def grow(x, y, a, n, k):
        t = math.radians(a)
        q = (x + n * math.sin(t), y - n * math.cos(t))
        lines.append([(x, y), q])
        if k:
            grow(*q, a - 32, n * .72, k - 1)
            grow(*q, a + 28, n * .72, k - 1)
    grow(x, y, a, n, 2)
    for col, extra in ((INK, 7), (color, 0)):
        for li in lines:
            p.line(li, col, w + extra)


def coral(p):
    rock = (150, 140, 190)
    floor_shadow(p, 1.3, 1.0)
    p.box(0, 0, 0, 1.3, .34, 1.0, rock, r=26, paint=[(oval(*iso(x, .34, z), 9, 5), dark(rock, .15)) for x, z in ((.2, .3), (1.1, .4), (.7, .9))])
    coral_branch(p, *iso(.32, .34, .3), -8, 38, (255, 130, 150))
    coral_branch(p, *iso(1.0, .34, .2), 10, 30, (255, 180, 90))


def aquarium(p):
    floor_shadow(p, 1.7, .7)
    p.box(0, 0, 0, 1.7, .4, .7, WOOD, r=6)
    p.box(.04, .4, .04, 1.66, 1.2, .66, (150, 222, 244), r=6, top=(120, 200, 236), left=(170, 230, 248), right=(130, 206, 236),
          paint=[([iso(0, .55, .66), iso(1.66, .52, .66), iso(1.66, .56, 0), iso(1.66, .3, 0), iso(1.66, .3, .66), iso(0, .3, .66)], (248, 218, 160))])
    for x, h in ((.2, .45), (1.5, .35)):
        weed(p, *iso(x, .45, .6), h * 110, (88, 184, 106))


def aquarium_front(p):
    f = front(.66)
    side = [iso(1.66, y, z) for y, z in ((1.2, .04), (1.2, .66), (.4, .66), (.4, .04))]
    for face in (quad(f, .04, .4, 1.66, 1.2), side):
        p.shape(face, (190, 236, 255, 60))
    for a in (.25, .37):
        p.line([f(a, .75), f(a + .12, 1.08)], (255, 255, 255, 255), 5)
    top = [iso(x, 1.2, z) for x, z in ((.04, .66), (1.66, .66), (1.66, .04))]
    p.line(top, INK, 13)
    p.line(top, METAL, 6)


def clam(p):
    c = (200, 150, 236)
    p.shadow(shift(disc(.55, 0, .55, .5), 6, 4))
    cx, cy = iso(.55, .28, .4)
    ribs = [([(cx, cy), (cx + 96 * math.cos(a), cy - 96 * math.sin(a))], dark(c, .2), 4) for a in (.45, .9, 1.35, 1.8, 2.25, 2.7)]
    lid = [(cx + (74 + 8 * abs(math.sin(a * 6))) * math.cos(a), cy - (74 + 8 * abs(math.sin(a * 6))) * math.sin(a))
           for a in (math.pi * i / 60 for i in range(61))]
    p.soft(lid, c, 5, 5, ribs)
    p.shape(oval(*iso(.55, .28, .55), 74, 34), (255, 200, 216))


def clam_front(p):
    c = (200, 150, 236)
    cx, cy = iso(.55, .28, .55)
    ribs = [([(cx + x, cy + 20), (cx + x * .5, cy + 60)], dark(c, .2), 4) for x in (-56, -34, -12, 12, 34, 56)]
    lip = [(cx + 78 * math.cos(a), cy + (34 + 7 * abs(math.sin(a * 6))) * math.sin(a)) for a in (math.pi * i / 60 for i in range(61))]
    p.soft(lip[::-1] + oval(cx, cy + 14, 62, 38, 0, 0, 180), c, 6, 5, ribs)


def weed(p, x, y, h, color):
    pts = [(x + 7 * math.sin(i * .9) * i / 5, y - h * i / 10) for i in range(11)]
    p.line(pts, INK, 15)
    p.line(pts, color, 8)


def seaweed(p):
    p.shadow(shift(disc(.28, 0, .28, .22), 6, 4))
    cx, cy = iso(.28, 0, .28)
    for dx, h, c in ((-12, 130, (70, 170, 120)), (14, 160, (88, 184, 106)), (-24, 80, (120, 205, 120)), (26, 95, (70, 170, 120)), (2, 110, (120, 205, 120))):
        weed(p, cx + dx, cy, h, c)
    p.soft(dome(cx, cy, 36, 14, 12), (150, 140, 190), 5, 4)


# ---- dinosaurs
TWIG = (190, 136, 84)


def nest(p):
    tub(p, .52, .24, (240, 206, 130))


def nest_front(p):
    tx, ty = iso(.52, .24, .52)
    twigs = [([(tx - 80 + i * 14, ty + 8 + (i % 3) * 14), (tx - 48 + i * 14, ty + 26 + (i * 5 % 3) * 12)], dark(TWIG, .3) if i % 2 else light(TWIG), 5)
             for i in range(12)]
    tub_front(p, .52, .24, TWIG, .84, twigs)


def log(p):
    floor_shadow(p, 1.9, .6)
    side = lambda z, y: iso(1.9, y, z)
    moss = [(flat(lambda x, z: iso(x, .42, z), x, .2, r, .22), (132, 200, 104)) for x, r in ((.3, .3), (1.0, .4), (1.6, .2))]
    p.box(0, 0, 0, 1.9, .42, .6, (170, 116, 78), r=16, top=(196, 140, 96), right=(240, 200, 146), paint=moss + [
        (flat(side, .3, .2, r, r), (206, 150, 100), 4) for r in (.17, .1, .04)] + [
        ([front(.6)(x, y), front(.6)(x + .5, y)], dark((170, 116, 78), .25), 4) for x, y in ((.1, .3), (.8, .15), (1.2, .3), (.3, .1))])


def dig_site(p):
    floor_shadow(p, 1.4, 1.0)
    sand = [iso(x, .2, z) for x, z in ((.08, .08), (1.32, .08), (1.32, .92), (.08, .92))]
    ripples = [([iso(x, .2, z), iso(x + .3, .2, z + .04)], (226, 186, 120), 4) for x, z in ((.2, .25), (.8, .2), (.3, .8), (.95, .75))]
    p.box(0, 0, 0, 1.4, .2, 1.0, WOOD, r=6, paint=[(sand, (248, 214, 150))] + ripples)


def palm(p):
    p.shadow(shift(disc(.3, 0, .3, .22), 6, 4))
    cx, cy = iso(.3, 0, .3)
    for i in range(8):
        x, y, r = cx + 10 * math.sin(i / 3), cy - 4 - i * 22, 13 - i * .6
        p.soft(rounded([(x - r, y - 24), (x + r, y - 24), (x + r * .8, y), (x - r * .8, y)], 4), (206, 150, 98), 4, 0, line=3)
    x, y, green = cx + 7, cy - 184, (88, 184, 106)
    for a in (-160, -20, -140, -40, -112, -68):
        t = math.radians(a)
        tip, mid = (x + 86 * math.cos(t), y + 52 * math.sin(t) + 34), (x + 52 * math.cos(t), y + 52 * math.sin(t) - 12)
        p.soft(smooth([(x, y), (mid[0], mid[1] - 9), tip, (mid[0] - 3, mid[1] + 13)]), green if a % 40 else light(green, .25), 3, 4,
               [([(x, y), mid, tip], dark(green), 2)], line=3)
    for dx in (-9, 8):
        p.soft(oval(x + dx, y + 8, 9, 9), (150, 92, 70), 2, 2, line=3)


def volcano(p):
    c, lava = (168, 116, 110), (255, 122, 60)
    cx, cy = iso(.75, 0, .75)
    p.shadow(oval(cx + 8, cy + 4, 104, 50))
    for x, y, r in ((-6, -206, 15), (14, -224, 20), (-10, -240, 13)):
        p.soft(oval(cx + x, cy + y, r, r * .85), (232, 224, 236), 3, 3, line=3)
    p.soft(smooth([(cx - 36, cy - 160), (cx + 36, cy - 160), (cx + 62, cy - 74), (cx + 102, cy + 10), (cx, cy + 46), (cx - 102, cy + 10), (cx - 62, cy - 74)]),
           c, 14, 4, [(smooth([(cx + a, cy + b) for a, b in q]), lava) for q in (
               ((-20, -168), (2, -168), (-4, -110), (-16, -70), (-30, -104)), ((8, -168), (32, -168), (40, -90), (34, -30), (20, -80)))])
    p.shape(oval(cx, cy - 162, 38, 15), dark(c, .4), [(oval(cx, cy - 158, 29, 10), (255, 200, 80))])


# ---- the witch's house
def hay(p):
    c = (250, 208, 104)
    floor_shadow(p, 1.4, .7)
    f = front(.7)
    straw = [([f(x, y), f(x + .12, y + .04)], dark(c, .25), 3) for x, y in ((.1, .1), (.35, .3), (.65, .12), (.9, .32), (1.15, .15), (.2, .4))]
    ropes = [([iso(x, .46, 0), iso(x, .46, .7), iso(x, 0, .7)], (214, 110, 80), 6) for x in (.35, 1.05)]
    p.box(0, 0, 0, 1.4, .46, .7, c, r=8, paint=straw + ropes)


def wardrobe(p):
    c = (128, 100, 170)
    floor_shadow(p, 1.5, .6)
    f = front(.6)
    p.box(0, 0, 0, 1.5, 1.85, .6, c, r=10, paint=[
        (rounded(quad(f, .12, .12, 1.38, 1.6), 10), (62, 44, 84)), (quad(f, .12, .12, 1.38, .24), (92, 68, 118)),
        (star(*f(.35, 1.4), 6), GOLD), (star(*f(1.1, 1.3), 8), GOLD)])
    p.box(-.03, 1.85, 0, 1.53, 1.95, .64, light(c, .2), r=5)
    p.shape([f(.55, 1.95), f(.95, 1.95), f(.75, 2.2)], PURPLE, [(flat(f, .75, 2.02, .06, .06), GOLD)])


def cauldron(p):
    tub(p, .42, .56, (110, 206, 90))
    cx, cy = iso(.42, .56, .42)
    for x, y, r in ((-20, -2, 11), (12, 6, 9), (20, -10, 13), (-4, -14, 8), (4, -34, 7), (-14, -52, 5)):
        p.shape(oval(cx + x, cy + y, r, r), (176, 240, 130), [(oval(cx + x - r * .3, cy + y - r * .3, r * .25, r * .25), WHITE)], line=3)


def cauldron_front(p):
    c = (86, 78, 112)
    x, y = iso(.42, .56, .42)
    tub_front(p, .42, .56, c, .72, [(star(x, y + 58, 14), light(c, .4)), (oval(x - 34, y + 48, 5, 16, 10), light(c, .3))], dark(c, .1))


def cobweb(p):
    lines = [[on_wall(.05, 2.45), on_wall(.05 + 1.15 * math.cos(a), 2.45 - 1.15 * math.sin(a))] for a in (0, .4, .8, 1.2, 1.57)]
    for k in (.35, .65, .95):
        lines.append([on_wall(.05 + 1.15 * k * r * math.cos(a), 2.45 - 1.15 * k * r * math.sin(a))
                      for i in range(9) for a, r in [(i * 1.57 / 8, 1 if i % 2 == 0 else .9)]])
    for li in lines:
        p.line(li, (240, 232, 250), 4)
    x, y = on_wall(.8, 1.3)
    p.line([on_wall(.8, 1.9), (x, y)], (240, 232, 250), 3)
    for s in (-1, 1):
        for a in (-9, 0, 9):
            p.line([(x, y), (x + s * 15, y + a - 5), (x + s * 20, y + a + 5)], INK, 3)
    p.soft(oval(x, y, 11, 11), PURPLE, 2, 2, line=3)
    for s in (-1, 1):
        p.shape(oval(x + s * 4, y - 2, 3.4, 3.4), WHITE, [(oval(x + s * 4, y - 1, 1.6, 1.6), INK)], line=0)


# ---- candy land
def cake(p):
    p.shadow(shift(disc(.7, 0, .7, .68), 8, 5))
    for r, y0, y1, c, ice in ((.68, 0, .42, (255, 226, 160), (255, 170, 200)), (.34, .42, .82, (206, 150, 110), WHITE)):
        tx, ty = iso(.7, y1, .7)
        bx, by = iso(.7, y0, .7)
        a, b = r * 141, r * 71
        drip = [(tx + a * 1.1 * math.cos(t), ty + b * math.sin(t) + 15 + 8 * math.sin(t * 9)) for t in (math.pi * i / 60 for i in range(61))]
        p.soft(oval(tx, ty, a, b, 0, 180, 0) + oval(bx, by, a, b, 0, 0, 180), c, 12, 0, [(drip + [(tx - a * 1.1, ty - 60), (tx + a * 1.1, ty - 60)], ice)])
        p.shape(oval(tx, ty, a, b), light(ice, .3), line=3)
        for i in range(12):
            t = i * 2.4
            p.shape(oval(tx + a * .86 * math.cos(t), ty + b * .86 * math.sin(t), 4, 3), (RED, YELLOW, MINT, PURPLE)[i % 4], line=0)


def jar(p):
    tub(p, .42, .06, (226, 246, 255))
    cx, cy = iso(.42, .95, .42)
    bx, by = iso(.42, 0, .42)
    p.shape(oval(cx, cy, 58, 28, 0, 180, 360) + oval(bx, by - 4, 58, 28, 0, 0, 180), (222, 244, 255, 150))


def jar_front(p):
    cx, cy = iso(.42, .95, .42)
    bx, by = iso(.42, 0, .42)
    p.shape(oval(cx, cy, 58, 28, 0, 180, 0) + oval(bx, by - 4, 58, 28, 0, 0, 180), (200, 236, 255, 70))
    p.line([(cx - 42, cy + 40), (cx - 42, cy + 88)], WHITE, 6)
    p.soft(oval(cx, cy - 14, 58, 26, 0, 180, 360) + oval(cx, cy + 2, 58, 28, 0, 0, 180), (255, 150, 185), 8, 3)
    p.soft(oval(cx, cy - 34, 13, 12), YELLOW, 3, 3)


def lolly_stand(p):
    c = (255, 180, 206)
    floor_shadow(p, 1.5, .6)
    f = front(.6)
    waves = [(flat(f, .12 + i * .25, .34, .13, .13), WHITE) for i in range(6)]
    p.box(0, 0, 0, 1.5, .34, .6, c, r=8, top=WHITE, paint=waves + [(oval(*iso(x, .34, .3), 9, 5), dark(c, .4)) for x in (.3, .75, 1.2)])


def candy_cane(p):
    p.shadow(shift(disc(.25, 0, .25, .18), 6, 4))
    cx, cy = iso(.25, 0, .25)
    pts = [(cx + 14, cy - i * 14) for i in range(11)]
    pts += [(cx - 10 + 24 * math.cos(a), cy - 142 - 24 * math.sin(a)) for a in (math.pi * i / 9 for i in range(1, 10))] + [(cx - 34, cy - 128)]
    p.line(pts, INK, 25)
    p.line(pts, WHITE, 17)
    for i in range(0, len(pts) - 1, 2):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        p.line([(x0 + (y1 - y0) * .35, y0 - (x1 - x0) * .35), (x1 - (y1 - y0) * .35, y1 + (x1 - x0) * .35)], RED, 7)
    p.soft(smooth([(cx + 14, cy - 60), (cx - 12, cy - 76), (cx - 12, cy - 46)]), MINT, 2, 2, line=3)
    p.soft(smooth([(cx + 14, cy - 60), (cx + 40, cy - 76), (cx + 40, cy - 46)]), MINT, 2, 2, line=3)


def ice_cream(p):
    p.shadow(shift(disc(.4, 0, .4, .3), 6, 4))
    cx, cy = iso(.4, 0, .4)
    glass = (190, 230, 250)
    p.soft(oval(cx, cy - 4, 32, 14), glass, 4, 3)
    p.line([(cx, cy - 8), (cx, cy - 40)], INK, 17)
    p.line([(cx, cy - 8), (cx, cy - 40)], glass, 9)
    for x, y, c in ((-24, -112, (255, 170, 200)), (24, -112, (150, 226, 190)), (0, -142, (255, 236, 180))):
        p.soft(oval(cx + x, cy + y, 31, 29), c, 6, 6, [(oval(cx + x - 10, cy + y - 12, 6, 4, -30), WHITE)])
    p.soft([(cx - 58, cy - 104), (cx + 58, cy - 104)] + oval(cx, cy - 58, 30, 24, 0, 0, 180), glass, 10, 0,
           [([(cx - 38, cy - 94), (cx - 24, cy - 58)], WHITE, 6)])
    p.box(.42, 1.35, .3, .5, 1.8, .38, (240, 180, 110), r=3, line=3)
    p.soft(oval(cx - 6, cy - 176, 11, 11), RED, 3, 3)
    p.line([(cx - 6, cy - 186), (cx + 2, cy - 200)], INK, 3)


# ---- pirates
def chest(p):
    c = (190, 116, 70)
    p.box(0, .42, 0, 1.25, .98, .2, c, r=22, paint=[([front(.2)(x, .4), front(.2)(x, 1.0)], GOLD, 10) for x in (.2, 1.05)]
          + [(rounded(quad(front(.2), .3, .5, .95, .86), 8), INSIDE)])
    crate(p, c, 1.25, .8, GOLD)
    for x, z in ((.3, .25), (.7, .3), (1.0, .2), (.5, .5), (.95, .55)):
        p.shape(oval(*iso(x, .42, z), 13, 7), light(GOLD), line=2)


def chest_front(p):
    crate_front(p, (190, 116, 70), 1.25, .8, GOLD)


def barrel(p):
    tub(p, .38, .66, INSIDE)


def barrel_front(p):
    c = (206, 146, 92)
    x, y = iso(.38, .66, .38)
    staves = [([(x + k * 52, y), (x + k * 45, y + 110)], dark(c, .25), 3) for k in (-.7, -.35, 0, .35, .7)]
    tub_front(p, .38, .66, c, .9, staves + bands(.38, .66, METAL, .72, .22))


def perch(p):
    c = (190, 130, 84)
    p.shadow(shift(disc(.75, 0, .25, .24), 6, 4))
    p.shape(disc(.75, .02, .25, .24), c)
    p.box(.7, 0, .2, .8, .95, .3, c, r=3)
    p.box(0, .92, .18, 1.5, 1.02, .32, light(c, .2), r=6)


def wheel(p):
    c, mid = (206, 140, 86), (.6, 1.7)
    at = lambda r, a: on_wall(mid[0] + r * math.cos(a), mid[1] + r * math.sin(a))
    for w, col in ((14, INK), (7, c)):
        for i in range(8):
            p.line([on_wall(*mid), at(.57, i * math.tau / 8)], col, w)
    ring = flat(on_wall, *mid, .4, .4)
    p.line(ring, INK, 20)
    p.line(ring, light(c, .2), 12)
    p.soft(flat(on_wall, *mid, .13, .13), GOLD, 3, 3)


def cannon(p):
    c = (92, 92, 124)
    floor_shadow(p, 1.3, .7)
    p.box(.05, .12, .1, 1.1, .34, .6, (190, 116, 70), r=6)
    a, b = iso(.1, .5, .35), iso(1.25, .62, .35)
    for w, col in ((62, INK), (54, c), ):
        p.line([a, b], col, w)
    p.line([(a[0] + 4, a[1] - 14), (b[0] - 6, b[1] - 14)], light(c, .4), 7)
    p.line([(b[0] - 24, b[1] - 32), (b[0] - 24, b[1] + 14)], GOLD, 7)
    p.shape(oval(b[0] + 8, b[1] + 3, 17, 24, -14), light(c, .15), [(oval(b[0] + 9, b[1] + 3, 11, 17, -14), INK)])
    for x in (.25, .95):
        q = iso(x, .17, .68)
        p.soft(oval(*q, 21, 22), WOOD, 4, 4, [(oval(*q, 12, 13), dark(WOOD), 4)])
        p.shape(oval(*q, 5, 5), GOLD, line=2)


# ---- the castle
def pillar(p):
    floor_shadow(p, .7, .7)
    p.box(.02, 0, .02, .68, .12, .68, STONE, r=4)
    p.box(.1, .12, .1, .6, .55, .6, light(STONE, .2), r=4, paint=[([front(.6)(x, .1), front(.6)(x, .56)], dark(STONE, .1), 5) for x in (.22, .35, .48)])
    p.box(.02, .55, .02, .68, .64, .68, STONE, r=4)
    p.box(.08, .64, .08, .62, .76, .62, RED, r=14)
    for x, z in ((.08, .6), (.6, .6), (.6, .08)):
        p.soft(oval(*iso(x, .68, z), 5, 5), GOLD, 1, 1, line=3)


def armory(p):
    p.box(0, 1.98, 0, 1.9, 2.12, .1, (170, 110, 76), r=5)
    for x in (.35, .95, 1.55):
        p.soft(oval(*iso(x, 2.02, .1), 7, 7), GOLD, 2, 2, line=3)


def hoard(p):
    cx, cy = iso(.8, 0, .7)
    p.shadow(oval(cx + 8, cy + 6, 118, 54))
    pts = smooth([(cx - 112, cy + 2), (cx - 76, cy - 40), (cx - 20, cy - 62), (cx + 50, cy - 56), (cx + 104, cy - 14), (cx + 84, cy + 34), (cx, cy + 54), (cx - 80, cy + 36)])
    p.soft(pts, GOLD, 8, 8)
    for i in range(34):
        a, r = i * 2.4, (i / 34) ** .5
        x, y = cx + 92 * r * math.cos(a), cy - 4 + 42 * r * math.sin(a)
        p.shape(oval(x, y, 11, 6, (i * 37) % 40 - 20), light(GOLD, .5 if i % 3 else .15), line=2)
    for x, y, c in ((-60, 16, RED), (30, 34, (92, 168, 245)), (76, 0, MINT)):
        p.shape([(cx + x - 10, cy + y), (cx + x - 5, cy + y - 9), (cx + x + 5, cy + y - 9), (cx + x + 10, cy + y), (cx + x, cy + y + 11)], c, line=3)


def throne(p):
    floor_shadow(p, 1.0, .9)
    f = front(.2)
    p.box(0, 0, 0, 1.0, 1.6, .2, GOLD, r=10, paint=[(rounded(quad(f, .14, .5, .86, 1.45), 12), RED), (star(*f(.5, 1.2), 12), GOLD)])
    for x in (.04, .96):
        p.soft(oval(*iso(x, 1.68, .1), 11, 11), RED, 3, 3)
    p.box(.05, 0, .2, .95, .42, .85, GOLD, r=6, top=RED)
    p.box(0, 0, .2, .16, .7, .9, GOLD, r=8)
    p.box(.12, .4, .2, .88, .52, .84, RED, r=12)
    p.box(.84, 0, .2, 1.0, .7, .9, GOLD, r=8)


def torch(p):
    x, y = on_wall(.22, 1.55)
    p.shape(oval(x, y - 34, 40, 44), (255, 214, 110, 90), line=0)
    p.line([(x - 2, y + 34), (x + 4, y - 8)], INK, 17)
    p.line([(x - 2, y + 34), (x + 4, y - 8)], (170, 110, 76), 9)
    p.shape(rounded([(x - 13, y - 16), (x + 19, y - 16), (x + 14, y + 2), (x - 8, y + 2)], 4), METAL)
    p.shape(smooth([(x + 3, y - 66), (x + 20, y - 36), (x + 14, y - 14), (x - 8, y - 14), (x - 14, y - 36)]), (255, 140, 60),
            [(smooth([(x + 3, y - 46), (x + 12, y - 28), (x + 3, y - 14), (x - 6, y - 28)]), (255, 230, 120))])


# ---- the ice world
def floe(p):
    floor_shadow(p, 1.7, 1.2)
    p.box(0, 0, 0, 1.7, .2, 1.2, (150, 208, 240), r=26, top=light(ICE, .6), paint=[
        ([iso(.3, .2, .2), iso(.6, .2, .35), iso(.7, .2, .7)], (176, 222, 246), 4), ([iso(1.2, .2, .9), iso(1.45, .2, .6)], (176, 222, 246), 4)])


def ice_hole(p):
    cx, cy = iso(.65, 0, .65)
    p.soft(oval(cx, cy - 6, 92, 46), light(ICE, .7), 3, 6)
    p.shape(oval(cx, cy - 6, 72, 34), (70, 150, 206), [(oval(cx, cy + 4, 70, 32), (104, 186, 230)), (oval(cx - 24, cy + 2, 18, 5), light(SKY, .5), 3),
                                                       (oval(cx + 30, cy - 8, 14, 4), light(SKY, .5), 3)])


def mitten_line(p):
    for x in (.05, 1.85):
        p.soft(oval(*on_wall(x, 2.2), 8, 8), WOOD, 2, 2)
    rope = [on_wall(.05 + 1.8 * i / 16, 2.2 - .5 * (i / 16) * (1 - i / 16)) for i in range(17)]
    p.line(rope, INK, 9)
    p.line(rope, (240, 206, 150), 4)


def snowman(p):
    p.shadow(shift(disc(.35, 0, .35, .3), 8, 4))
    cx, cy = iso(.35, 0, .35)
    for s in (-1, 1):
        p.line([(cx + s * 24, cy - 78), (cx + s * 52, cy - 98), (cx + s * 60, cy - 94)], INK, 5)
    for y, r in ((-28, 38), (-78, 29), (-118, 23)):
        p.soft(oval(cx, cy + y, r, r * .94), WHITE, 7, 6)
    for y in (-88, -72, -40):
        p.shape(oval(cx, cy + y, 3.6, 3.6), INK, line=0)
    p.shape(rounded([(cx - 25, cy - 106), (cx + 25, cy - 106), (cx + 24, cy - 94), (cx - 24, cy - 94)], 5), RED)
    p.shape(rounded([(cx + 6, cy - 98), (cx + 18, cy - 98), (cx + 20, cy - 68), (cx + 8, cy - 68)], 3), RED)
    for s in (-1, 1):
        p.shape(oval(cx + s * 8, cy - 124, 3, 4), INK, line=0)
    p.shape([(cx, cy - 120), (cx + 24, cy - 114), (cx, cy - 112)], (255, 150, 60), line=3)
    p.shape(oval(cx, cy - 138, 28, 8), PURPLE)
    p.soft(rounded([(cx - 18, cy - 172), (cx + 18, cy - 172), (cx + 18, cy - 138), (cx - 18, cy - 138)], 4), PURPLE, 6, 0,
           [([(cx - 20, cy - 146), (cx + 20, cy - 146)], GOLD, 7)])


def igloo(p):
    c = (226, 244, 255)
    cx, cy = iso(.85, 0, .85)
    p.shadow(oval(cx + 8, cy + 5, 118, 58))
    rows = [(oval(cx, cy + 6 - i * 34, 114 - i * i * 7, 50 - i * 8, 0, 0, 180), (150, 200, 232), 4) for i in range(1, 4)]
    joints = [([(cx + x, cy + y), (cx + x * .94, cy + y - 32)], (150, 200, 232), 4) for x, y in (
        (-70, 38), (70, 38), (-96, -12), (-40, 8), (30, 10), (88, -8), (-66, -44), (0, -28), (60, -46))]
    p.soft(dome(cx, cy, 112, 118, 54), c, 14, 6, rows + joints)
    # the way in, towards the left front
    x, y = cx - 46, cy + 34
    p.soft(dome(x, y, 42, 62, 16), light(c, .5), 6, 4)
    p.shape(dome(x - 6, y + 5, 27, 44, 9), (70, 104, 160))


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
    # space
    "ufo": _kind("Flying saucer", 1.7, 1.7, .9, ufo, slots={"alien": [(.5, .43, .95), (.95, .43, .5), (.95, .43, .95)]}),
    "launch pad": _kind("Launch pad", 1.6, .8, .5, launch_pad, slots={"rocket": [(x, .24, .4) for x in (.32, .8, 1.28)]}),
    "planet shelf": _kind("Planet shelf", 1.9, .34, 2.2, rack((92, 104, 176)), "wall",
                          slots={"planet": [(x, 1.8, .17) for x in (.35, .95, 1.55)]}),
    "console": _kind("Control desk", 1.5, .7, 1.4, console, slots={"mug": [(1.2, .68, .45)]}),
    "porthole": _kind("Porthole", 1.2, .06, 2.4, porthole, "wall"),
    # under water
    "aquarium": _kind("Aquarium", 1.7, .7, 1.5, aquarium, "floor wall", aquarium_front,
                      {"fish": [(.4, .62, .3), (1.25, .68, .3), (.82, .86, .3)]}),
    "clam": _kind("Giant clam", 1.1, 1.1, 1.0, clam, front=clam_front,
                  slots={"shell": [(.75, .26, .35), (.35, .26, .75), (.62, .26, .62)]}),
    "coral": _kind("Coral rock", 1.3, 1.0, 1.4, coral, slots={"starfish": [(.75, .34, .45), (.35, .34, .75), (1.0, .34, .75)]}),
    "seaweed": _kind("Seaweed", .56, .56, 1.6, seaweed),
    # dinosaurs
    "nest": _kind("Dinosaur nest", 1.04, 1.04, .5, nest, front=nest_front,
                  slots={"egg": [(.52, .2, .3), (.3, .2, .52), (.75, .2, .5), (.5, .2, .75)]}),
    "log": _kind("Mossy log", 1.9, .6, .6, log, slots={"dino": [(.45, .42, .3), (1.4, .42, .3)]}),
    "dig site": _kind("Dig site", 1.4, 1.0, .5, dig_site, slots={"bone": [(.4, .2, .35), (1.0, .2, .3), (.4, .2, .75), (1.0, .2, .7)]}),
    "palm": _kind("Palm tree", .6, .6, 2.1, palm),
    "volcano": _kind("Volcano", 1.5, 1.5, 1.7, volcano, "floor wall"),
    # the witch's house
    "potion shelf": _kind("Potion shelf", 1.9, .34, 2.2, rack((150, 112, 180)), "wall",
                          slots={"potion": [(.28 + i * .45, 1.8, .17) for i in range(4)]}),
    "hay": _kind("Hay bale", 1.4, .7, .7, hay, slots={"pumpkin": [(.35, .46, .35), (1.05, .46, .35)]}),
    "wardrobe": _kind("Haunted wardrobe", 1.5, .6, 2.3, wardrobe, "floor wall", slots={"ghost": [(.45, .22, .5), (1.05, .22, .5), (.75, .85, .5)]}),
    "cauldron": _kind("Cauldron", .84, .84, 1.3, cauldron, front=cauldron_front),
    "cobweb": _kind("Cobweb", 1.25, .06, 2.5, cobweb, "wall"),
    # candy land
    "cake": _kind("Giant cake", 1.4, 1.4, 1.1, cake,
                  slots={"cupcake": [(.7, .82, .7), (1.15, .42, .4), (.4, .42, 1.15), (1.1, .42, .85), (.8, .42, 1.12)]}),
    "candy jar": _kind("Candy jar", .84, .84, 1.4, jar, front=jar_front,
                       slots={"gummy bear": [(.55, .06, .3), (.3, .06, .55), (.52, .06, .52)]}),
    "lolly stand": _kind("Lollipop stand", 1.5, .6, .6, lolly_stand, slots={"lollipop": [(x, .34, .3) for x in (.3, .75, 1.2)]}),
    "candy cane": _kind("Candy cane", .5, .5, 1.6, candy_cane),
    "ice cream": _kind("Ice cream", .8, .8, 1.9, ice_cream),
    # pirates
    "chest": _kind("Treasure chest", 1.25, .8, 1.2, chest, front=chest_front,
                   slots={"coins": [(.35, .34, .35), (.85, .34, .35), (.4, .3, .6), (.9, .3, .6)]}),
    "barrel": _kind("Barrel", .76, .76, .9, barrel, front=barrel_front,
                    slots={"bottle": [(.38, .5, .18), (.2, .5, .4), (.5, .48, .5)]}),
    "perch": _kind("Parrot perch", 1.5, .5, 1.1, perch, slots={"parrot": [(.3, 1.02, .25), (1.2, 1.02, .25)]}),
    "cannon": _kind("Cannon", 1.3, .7, 1.0, cannon),
    "wheel": _kind("Ship's wheel", 1.2, .06, 2.4, wheel, "wall"),
    # the castle
    "pillar": _kind("Crown pillar", .7, .7, .8, pillar, slots={"crown": [(.35, .76, .35)]}),
    "armory": _kind("Shield rack", 1.9, .1, 2.2, armory, "wall", slots={"shield": [(x, 1.38, .1) for x in (.35, .95, 1.55)]}),
    "hoard": _kind("Dragon hoard", 1.6, 1.4, .8, hoard, slots={"dragon": [(1.15, .32, .45), (.45, .3, .85), (1.05, .1, .95)]}),
    "throne": _kind("Throne", 1.0, .9, 1.9, throne, "floor wall", slots={"pillow": [(.5, .52, .5)]}),
    "torch": _kind("Torch", .45, .1, 2.2, torch, "wall"),
    # the ice world
    "floe": _kind("Ice floe", 1.7, 1.2, .4, floe, slots={"penguin": [(.95, .2, .3), (1.4, .2, .5), (.35, .2, .75), (.95, .2, .85)]}),
    "ice hole": _kind("Ice hole", 1.3, 1.3, .2, ice_hole, slots={"fish": [(.85, -.05, .5), (.55, -.05, .85)]}),
    "mitten line": _kind("Mitten line", 1.9, .06, 2.3, mitten_line, "wall",
                         slots={"mitten": [(x, y, .06) for x, y in ((.3, 1.6), (.74, 1.55), (1.18, 1.55), (1.62, 1.6))]}),
    "snowman": _kind("Snowman", .7, .7, 1.4, snowman),
    "igloo": _kind("Igloo", 1.7, 1.7, 1.3, igloo, "floor wall"),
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

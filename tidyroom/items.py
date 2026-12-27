"""The things to tidy: how each one looks lying around and put away.

Every painter draws around (0, 0), the point where the thing touches the ground.
"""
import math
from functools import lru_cache, partial

from .art import INK, WHITE, Pen, dark, heart, iso, light, oval, rounded, shift, smooth, star

ANCHOR = (75, 130)


def book(color):
    def paint(p, tidy):
        if tidy:
            spine = [iso(x, y, .14) for x, y in ((-.06, .30), (.06, .30), (.06, .24), (-.06, .24))]
            p.box(-.055, 0, -.14, .055, .42, .14, color, r=4, line=3, top=WHITE, paint=[(spine, WHITE)])
        else:
            pages = [iso(.21, y, z) for y, z in ((.09, -.2), (.09, .2), (.025, .2), (.025, -.2))]
            p.shadow(shift(oval(0, 0, 48, 24), 4, 5))
            p.box(-.21, 0, -.16, .21, .115, .16, color, r=5, line=3,
                  paint=[(pages, WHITE), (star(*iso(0, .115, 0), 13, 1.6), light(color, .75))])
    return paint


def shirt(c, p, tidy):
    if tidy:
        p.box(-.2, 0, -.17, .2, .16, .17, c, r=16)
        p.shape(oval(*iso(-.05, .16, -.05), 15, 7), dark(c), line=3)
        return
    flat = [(-.13, -.3), (-.34, -.2), (-.4, .0), (-.24, .05), (-.23, .33), (.23, .33), (.24, .05), (.4, .0),
            (.34, -.2), (.13, -.3), (0, -.23)]
    pts = rounded([iso(x, .03, z) for x, z in flat], 9)
    p.shadow(shift(pts, 5, 7))
    p.soft(pts, c, 4, 5, [([iso(-.24, .03, .1), iso(.24, .03, .1)], WHITE, 6),
                          ([iso(-.24, .03, .2), iso(.24, .03, .2)], WHITE, 6)])


def sock(c, p, tidy):
    pts = smooth([iso(x, .04, z) for x, z in ((-.12, -.26), (.05, -.26), (.05, .02), (.2, .08), (.24, .2),
                                              (.1, .25), (-.1, .2), (-.13, .05))])
    if not tidy:
        p.shadow(shift(pts, 4, 6))
    p.soft(pts, c, 3, 4, [([iso(-.2, .04, -.22), iso(.12, .04, -.22)], WHITE, 10),
                          ([iso(-.2, .04, -.08), iso(.12, .04, -.08)], (255, 209, 92), 6),
                          (oval(*iso(.2, .04, .18), 13, 10), (255, 209, 92))])


def block(color, mark):
    def paint(p, tidy):
        if not tidy:
            p.shadow(shift(oval(0, 0, 32, 17), 4, 4))
        cx, cy = iso(0, .13, .13)
        pic = star(cx, cy, 10) if mark == "star" else heart(cx, cy, 9)
        p.box(-.13, 0, -.13, .13, .26, .13, color, r=6, paint=[(pic, WHITE)])
    return paint


def ball(p, tidy):
    c = (255, 200, 61)
    if not tidy:
        p.shadow(shift(oval(0, -2, 30, 13), 5, 3))
    pts = oval(0, -27, 28, 28)
    p.soft(pts, c, 6, 7, [(oval(-2, -14, 34, 13, -14), WHITE, 9), (star(-5, -35, 12), (255, 122, 107))])
    p.shape(oval(-13, -42, 6, 4, -35), WHITE, line=0)


def teddy(c, p, tidy):
    belly = light(c, .65)
    if not tidy:
        p.shadow(shift(oval(0, 0, 42, 15), 4, 2))
    for s in (-1, 1):
        p.soft(oval(s * 24, -39, 10, 18, s * -28), c, 3, 3)
    p.soft(oval(0, -30, 27, 29), c, 5, 5, [(oval(-1, -26, 16, 18), belly)])
    for s in (-1, 1):
        p.soft(oval(s * 21, -8, 14, 12), c, 3, 3, [(oval(s * 22, -8, 7, 6), belly)])
        p.soft(oval(s * 22, -92, 11, 11), c, 2, 2, [(oval(s * 21, -91, 5, 5), belly)])
    p.soft(oval(0, -72, 30, 26), c, 5, 5, [(oval(0, -62, 14, 11), belly)])
    for s in (-1, 1):
        p.shape(oval(s * 12, -76, 3.4, 4.4), INK, line=0)
        p.shape(oval(s * 19, -66, 5, 3), (255, 150, 130), line=0)
    p.shape(oval(0, -67, 5, 3.6), INK, line=0)
    p.line(oval(0, -62, 5, 4, 0, 20, 160), INK, 2)


def pillow(color):
    def paint(p, tidy):
        flat = ((-.3, -.24), (0, -.2), (.3, -.24), (.26, 0), (.3, .24), (0, .2), (-.3, .24), (-.26, 0))
        pts = smooth([iso(x, .1, z) for x, z in flat])
        if not tidy:
            p.shadow(shift(pts, 4, 16))
        low = shift(pts, 0, 8)
        p.shape(low, dark(color))
        p.soft(pts, color, 3, 4, [(oval(*iso(-.05, .1, -.03), 20, 8), light(color, .6))], line=3)
    return paint


def mug(c, p, tidy):
    p.shadow(shift(oval(0, -3, 21, 10), 4, 3))
    p.line(oval(20, -23, 11, 11), INK, 12)
    p.line(oval(20, -23, 11, 11), c, 5)
    body = oval(0, -39, 18, 8, 0, 180, 0)[:1] + [(-18, -8)] + oval(0, -8, 18, 8, 0, 180, 0) + [(18, -39)]
    p.soft(body, c, 6, 0, [(heart(-3, -20, 7), WHITE)])
    p.shape(oval(0, -39, 18, 8), light(c), [(oval(0, -36, 14, 6), (110, 62, 50))], line=3)


def shoes(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, -2, 36, 14), 4, 4))
    for x, y in ((-7, -11), (7, 0)):
        p.soft(shift(smooth([(-22, -3), (-22, -22), (-10, -25), (-1, -15), (15, -12), (22, -3)]), x, y), c, 3, 4,
               [([(x - 26, y - 3), (x + 26, y - 3)], WHITE, 7), ([(x - 2, y - 17), (x + 4, y - 10)], WHITE, 3)], line=3)


def plate(p, tidy):
    c = (150, 205, 250)
    if tidy:            # upright in the rack
        for r, col in ((.2, WHITE), (.12, c)):
            p.shape([iso(0, .2 + r * math.sin(a), r * math.cos(a)) for a in (i * math.tau / 32 for i in range(32))], col, line=3)
        return
    p.shadow(shift(oval(0, 0, 36, 18), 4, 5))
    p.shape(oval(0, -1, 34, 17), dark(WHITE))
    p.shape(oval(0, -4, 34, 17), WHITE, [(oval(0, -4, 25, 12), c), (oval(0, -3, 20, 9), WHITE)], line=3)


def fruit(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, -1, 17, 8), 4, 2))
    p.soft(smooth([(0, -27), (12, -30), (18, -17), (10, -2), (0, -3), (-10, -2), (-18, -17), (-12, -30)]), c, 4, 4,
           [(oval(-8, -20, 3, 5, 20), WHITE)], line=3)
    p.line([(0, -26), (2, -36)], INK, 3)
    p.shape(oval(9, -36, 8, 4, -20), (88, 184, 106), line=2)


def duck(p, tidy):
    c = (255, 214, 76)
    if not tidy:
        p.shadow(shift(oval(0, 0, 26, 11), 4, 3))
    p.soft(smooth([(-28, -26), (-14, -20), (8, -24), (24, -16), (16, -1), (-14, -1), (-26, -12)]), c, 4, 5)
    p.shape(oval(26, -38, 9, 5), (255, 140, 66), line=3)
    p.soft(oval(9, -38, 16, 15), c, 3, 4)
    p.shape(oval(13, -42, 2.6, 3.6), INK, line=0)
    p.line(oval(-5, -14, 9, 6, 0, 10, 170), dark(c, .4), 3)


# ---------------------------------------------------------------- things from the wilder worlds
def eyes(p, x, y, gap, r=3.4):
    for s in (-1, 1):
        p.shape(oval(x + s * gap, y, r, r * 1.3), INK, line=0)


def smile(p, x, y, r=5):
    p.line(oval(x, y, r, r * .8, 0, 20, 160), INK, 2)


def alien(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, 0, 26, 11), 4, 2))
    for s in (-1, 1):
        p.line([(s * 9, -62), (s * 17, -82)], INK, 4)
        p.soft(oval(s * 17, -84, 6, 6), YELLOW, 1, 1, line=3)
        p.soft(oval(s * 10, -4, 9, 6), c, 2, 2, line=3)
    p.soft(oval(0, -18, 16, 18), c, 4, 4, [(oval(0, -14, 9, 10), light(c, .6))])
    p.soft(smooth([(-29, -56), (0, -74), (29, -56), (14, -33), (-14, -33)]), c, 4, 4)
    for s in (-1, 1):
        p.shape(oval(s * 12, -52, 7, 10, s * 24), INK, line=0)
        p.shape(oval(s * 12 - 2, -56, 2.4, 3), WHITE, line=0)
    smile(p, 0, -40, 4)


def rocket(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, 0, 28, 12), 5, 2))
    p.soft([(-13, -34), (-30, -12), (-30, 2), (-12, -8)], c, 2, 2)
    p.soft([(13, -34), (30, -12), (30, 2), (12, -8)], c, 2, 2)
    hull = smooth([(0, -98), (17, -66), (18, -34), (12, -8), (-12, -8), (-18, -34), (-17, -66)])
    p.soft(hull, WHITE, 7, 0, [([(-40, -110), (40, -110), (40, -70), (-40, -70)], c), ([(-40, -18), (40, -18)], c, 7)])
    p.shape(oval(0, -48, 10, 10), (150, 215, 255), [(oval(-3, -52, 4, 3), WHITE)])


def planet(c, ring, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, 0, 25, 11), 5, 3))
    p.soft(oval(0, -27, 25, 25), c, 5, 6, [(oval(0, -36, 30, 8, -14), light(c), 5), (oval(4, -16, 30, 8, -14), dark(c, .15), 5)])
    band = oval(0, -27, 38, 11, -16, -20, 200)
    p.line(band, INK, 10)
    p.line(band, ring, 5)


def fish(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(-2, -2, 32, 11), 4, 4))
    p.soft(smooth([(14, -20), (36, -38), (33, -20), (36, -3)]), dark(c, .12), 2, 2)
    p.soft(smooth([(-8, -34), (4, -46), (12, -32)]), dark(c, .12), 2, 2, line=3)
    p.soft(oval(-6, -20, 27, 17), c, 3, 5, [(oval(4, -20, 8, 20), WHITE, 6), (oval(16, -20, 8, 20), WHITE, 5)])
    p.shape(oval(-19, -25, 6, 6), WHITE, [(oval(-20, -25, 3, 3.5), INK)], line=2)
    smile(p, -26, -16, 4)


def fan(cx, cy, r, bumps):
    """A scallop shell: a half circle with a wavy edge."""
    pts = [(cx + (r + r * .09 * abs(math.sin(a * bumps))) * math.cos(a), cy - (r + r * .09 * abs(math.sin(a * bumps))) * math.sin(a))
           for a in (math.pi * i / 48 for i in range(49))]
    return pts + [(cx - r * .3, cy + r * .3), (cx + r * .3, cy + r * .3)]


def shell(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, 0, 30, 11), 4, 3))
    ribs = [([(0, -4), (40 * math.cos(a), -10 - 40 * math.sin(a))], dark(c, .22), 3) for a in (.5, 1.05, 1.57, 2.1, 2.65)]
    p.soft(fan(0, -10, 28, 5), c, 3, 4, ribs)


def starfish(c, p, tidy):
    pts = smooth([(x, y * .72 - 14) for x, y in star(0, 0, 33)])
    if not tidy:
        p.shadow(shift(pts, 4, 7))
    dots = [(oval(17 * math.cos(a), 12 * math.sin(a) - 14, 3, 2.4), light(c, .6)) for a in (math.radians(-90 + i * 72) for i in range(5))]
    p.soft(pts, c, 3, 4, dots)
    eyes(p, 0, -16, 5, 2.4)
    smile(p, 0, -12, 4)


def egg(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, -1, 22, 10), 5, 3))
    p.soft(smooth([(0, -58), (17, -40), (21, -20), (12, -2), (-12, -2), (-21, -20), (-17, -40)]), light(c, .65), 5, 5,
           [(oval(x, y, r, r), c) for x, y, r in ((-10, -36, 6), (8, -44, 4), (11, -22, 7), (-7, -14, 5), (0, -30, 3))])


def dino(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, 0, 38, 11), 4, 2))
    pts = smooth([(-56, -16), (-30, -34), (-8, -46), (8, -44), (16, -66), (22, -88), (40, -92), (50, -80), (36, -72),
                  (32, -50), (26, -24), (24, 0), (10, 0), (8, -14), (-10, -14), (-12, 0), (-26, 0), (-28, -16)], 6)
    p.soft(pts, c, 4, 5, [(oval(x, y, r, r), light(c, .5)) for x, y, r in ((-16, -36, 5), (-2, -38, 6), (14, -46, 4), (-28, -26, 3))]
           + [(oval(0, -10, 24, 9), light(c, .55))])
    p.shape(oval(34, -83, 3, 4), INK, line=0)
    p.shape(oval(41, -76, 4, 2.6), (255, 150, 130), line=0)


def bone(p, tidy):
    c = (255, 246, 226)
    knobs = [(-24, -8), (-19, 0), (19, -20), (24, -12)]
    if not tidy:
        p.shadow(shift(oval(0, -4, 32, 12, -14), 4, 5))
    for grow, col in ((4, INK), (0, c)):
        p.line([(-20, -5), (20, -15)], col, 11 + grow * 2)
        for x, y in knobs:
            p.shape(oval(x, y, 7 + grow, 7 + grow), col, line=0)
    p.line([(-14, -2), (16, -10)], dark(c, .2), 3)


def potion(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, 0, 23, 10), 4, 3))
    glass = smooth([(-7, -58), (7, -58), (8, -40), (23, -22), (15, -1), (-15, -1), (-23, -22), (-8, -40)])
    p.soft(glass, (226, 240, 255), 3, 3, [([(-40, -28), (40, -28), (40, 9), (-40, 9)], c), (oval(-6, -14, 4, 4), light(c, .7)),
                                          (oval(6, -20, 3, 3), light(c, .7)), ([(-14, -24), (-15, -14)], WHITE, 3)])
    p.shape(rounded([(-8, -68), (8, -68), (7, -55), (-7, -55)], 3), (205, 139, 84), line=3)


def pumpkin(p, tidy):
    c = (255, 146, 58)
    if not tidy:
        p.shadow(shift(oval(0, -1, 32, 12), 5, 3))
    p.line([(0, -44), (4, -56)], INK, 11)
    p.line([(0, -44), (4, -56)], (104, 160, 84), 5)
    for x, rx in ((-16, 17), (16, 17), (0, 17)):
        p.soft(oval(x, -23, rx, 23), c, 4, 4, line=3)
    for s in (-1, 1):
        p.shape([(s * 5, -24), (s * 17, -24), (s * 12, -34)], INK, line=0)
    p.shape([(-15, -17), (-6, -13), (0, -16), (6, -13), (15, -17), (8, -6), (-8, -6)], INK, line=0)


def ghost(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, 2, 24, 9), 4, 2))
    hem = [(24 - i * 6, -4 - (6 if i % 2 else 0)) for i in range(9)]
    pts = rounded(oval(0, -48, 24, 26, 0, 180, 360) + hem, 3)
    p.soft(pts, c, 5, 4)
    eyes(p, 0, -50, 9, 4)
    p.shape(oval(0, -38, 5, 6), INK, line=0)
    for s in (-1, 1):
        p.shape(oval(s * 17, -42, 4, 3), (255, 170, 190), line=0)


def lollipop(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, 0, 14, 6), 4, 2))
    p.line([(0, 0), (0, -44)], INK, 10)
    p.line([(0, 0), (0, -44)], WHITE, 5)
    swirl = [(a * 1.5 * math.cos(a), -66 + a * 1.5 * math.sin(a)) for a in (i * .35 for i in range(54))]
    p.soft(oval(0, -66, 27, 27), c, 3, 4, [(swirl, WHITE, 6)])


def cupcake(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, -1, 24, 10), 4, 3))
    wrap = (126, 200, 226)
    p.soft(rounded([(-23, -26), (23, -26), (16, 0), (-16, 0)], 5), wrap, 5, 0,
           [([(x, -28), (x * .7, 2)], light(wrap, .5), 3) for x in (-14, -5, 5, 14)])
    for y, r in ((-29, 27), (-41, 20), (-51, 12)):
        p.soft(oval(0, y, r, 11), c, 4, 3, line=3)
    for x, y, col in ((-14, -30, YELLOW), (8, -27, WHITE), (-4, -41, TEAL), (13, -38, YELLOW)):
        p.shape(oval(x, y, 2.6, 2.6), col, line=0)
    p.soft(oval(0, -62, 7, 7), RED, 2, 2, line=3)


def gummy(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, 0, 26, 10), 4, 2))
    for s in (-1, 1):
        p.soft(oval(s * 12, -5, 10, 8), c, 2, 2, line=3)
        p.soft(oval(s * 13, -57, 6, 6), c, 1, 1, line=3)
    p.soft(oval(0, -21, 17, 19), c, 4, 4, [(oval(-5, -26, 5, 8, 15), light(c, .6))], line=3)
    for s in (-1, 1):
        p.soft(oval(s * 15, -25, 6, 9, s * -30), c, 2, 2, line=3)
    p.soft(oval(0, -46, 17, 14), c, 3, 3, [(oval(-7, -51, 5, 3, -25), light(c, .7))], line=3)
    eyes(p, 0, -47, 6, 2.2)
    smile(p, 0, -42, 4)


def coins(p, tidy):
    c = (255, 206, 70)
    if not tidy:
        p.shadow(shift(oval(2, 0, 28, 12), 4, 3))
    for x, y in ((3, -5), (-3, -12), (2, -19)):
        p.shape(oval(x, y, 25, 12), dark(c))
        p.shape(oval(x, y - 5, 25, 12), c, line=3)
    p.shape(star(2, -24, 11, 1.5), light(c, .6), line=2)


def bottle(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(0, 0, 18, 8), 4, 3))
    p.soft(rounded([(-15, 0), (-15, -36), (-6, -50), (-6, -64), (6, -64), (6, -50), (15, -36), (15, 0)], 7), c, 4, 2,
           [([(-9, -34), (-9, -10)], light(c, .7), 4)])
    p.shape(rounded([(-6, -74), (6, -74), (6, -62), (-6, -62)], 3), (205, 139, 84), line=3)
    p.shape(rounded([(-2, -30), (14, -30), (14, -10), (-2, -10)], 2), (255, 240, 206), [([(2, -24), (10, -16)], RED, 3), ([(10, -24), (2, -16)], RED, 3)], line=2)


def parrot(c, p, tidy):
    if not tidy:
        p.shadow(shift(oval(2, 0, 24, 9), 4, 2))
    p.soft(smooth([(-6, -20), (-30, 6), (-24, 14), (4, -8)]), BLUE, 2, 2, line=3)
    for s in (0, 11):
        p.line([(s - 2, -6), (s - 2, 0)], INK, 6)
    p.soft(smooth([(4, -74), (22, -62), (20, -36), (10, -6), (-8, -6), (-14, -34), (-12, -62)]), c, 4, 4)
    p.soft(smooth([(-14, -46), (2, -42), (2, -20), (-14, -10)]), YELLOW, 3, 3, [([(-16, -22), (4, -26)], (92, 200, 120), 8)], line=3)
    p.shape(oval(12, -58, 9, 9), WHITE, [(oval(14, -58, 3, 4), INK)], line=0)
    p.soft(smooth([(18, -62), (33, -56), (26, -42), (19, -48)]), (255, 180, 70), 2, 2, line=3)


def crown(c, p, tidy):
    gold = (255, 206, 70)
    if not tidy:
        p.shadow(shift(oval(0, -2, 31, 12), 4, 4))
    p.shape(oval(0, -28, 27, 10), dark(gold, .4), line=3)
    pts = [(-29, -44), (-16, -28), (-9, -52), (0, -30), (9, -52), (16, -28), (29, -44), (25, -6), (12, 0), (-12, 0), (-25, -6)]
    p.soft(rounded(pts, 3), gold, 4, 2, [(oval(0, -12, 7, 6), c), (oval(-16, -14, 4, 4), WHITE), (oval(16, -14, 4, 4), WHITE)])
    for x, y in ((-29, -46), (-9, -55), (9, -55), (29, -46)):
        p.soft(oval(x, y, 5, 5), c, 1, 1, line=3)


def flat_thing(tidy):
    """Hung on a wall or lying on the floor."""
    return (lambda x, y: iso(x, y, 0)) if tidy else (lambda x, y: iso(x, .03, .28 - y))


def shield(c, p, tidy):
    f = flat_thing(tidy)
    pts = smooth([f(*q) for q in ((-.24, .6), (0, .66), (.24, .6), (.24, .3), (0, 0), (-.24, .3))])
    if not tidy:
        p.shadow(shift(pts, 5, 7))
    p.soft(pts, c, 4, 4, [([f(0, .8), f(0, -.1)], WHITE, 12), ([f(-.4, .38), f(.4, .38)], WHITE, 12)])
    p.line(pts + pts[:1], (255, 206, 70), 3)
    p.soft(oval(*f(0, .38), 9, 9), (255, 206, 70), 2, 2, line=3)


def dragon(c, p, tidy):
    belly = (255, 226, 150)
    if not tidy:
        p.shadow(shift(oval(0, 0, 36, 13), 4, 2))
    for s in (-1, 1):
        p.soft([(s * 12, -36), (s * 34, -66), (s * 50, -52), (s * 40, -46), (s * 38, -34), (s * 26, -34), (s * 18, -22)],
               light(c, .35), 2, 3)
    p.soft(smooth([(14, -12), (34, -10), (46, -22), (50, -8), (34, 3), (10, 0)]), c, 2, 3)
    p.soft(oval(0, -22, 22, 23), c, 4, 4, [(oval(-1, -18, 13, 16), belly)] + [([(-14, y), (12, y)], dark(belly, .2), 2) for y in (-26, -18, -10)])
    for s in (-1, 1):
        p.soft(oval(s * 15, -4, 11, 7), c, 2, 2, line=3)
        p.soft([(s * 9, -76), (s * 20, -92), (s * 20, -70)], (255, 240, 206), 1, 1, line=3)
    p.soft(oval(0, -62, 25, 20), c, 4, 4, [(oval(0, -53, 17, 10), light(c, .35))])
    eyes(p, 0, -67, 10, 3.6)
    for s in (-1, 1):
        p.shape(oval(s * 5, -56, 2, 1.6), INK, line=0)
    smile(p, 0, -52, 6)


def penguin(c, p, tidy):
    coat = (72, 84, 130)
    if not tidy:
        p.shadow(shift(oval(0, 0, 27, 11), 4, 2))
    for s in (-1, 1):
        p.soft(oval(s * 10, -2, 11, 6), (255, 170, 70), 2, 2, line=3)
        p.soft(oval(s * 25, -30, 7, 17, s * -22), coat, 2, 2, line=3)
    p.soft(smooth([(0, -80), (20, -66), (25, -30), (15, -4), (-15, -4), (-25, -30), (-20, -66)]), coat, 4, 4,
           [(oval(0, -24, 17, 24), WHITE), (oval(-8, -58, 10, 11), WHITE), (oval(8, -58, 10, 11), WHITE)])
    eyes(p, 0, -60, 7, 2.8)
    p.shape([(-6, -54), (6, -54), (0, -46)], (255, 170, 70), line=2)
    p.shape(rounded([(-21, -46), (21, -46), (22, -36), (-22, -36)], 5), c, line=3)
    p.shape(rounded([(6, -40), (16, -40), (18, -20), (8, -20)], 3), c, line=3)


def mitten(c, p, tidy):
    f = flat_thing(tidy)
    pts = smooth([f(*q) for q in ((-.14, .54), (.14, .54), (.15, .3), (.27, .34), (.26, .2), (.14, .12), (0, .02), (-.15, .12))])
    if not tidy:
        p.shadow(shift(pts, 4, 6))
    p.soft(pts, c, 3, 4, [([f(-.3, .5), f(.3, .5)], WHITE, 13), (heart(*f(0, .24), 9), WHITE)])


RED, ORANGE, YELLOW, GREEN = (236, 92, 88), (255, 160, 70), (255, 193, 66), (104, 190, 116)
TEAL, BLUE, PURPLE, PINK = (74, 190, 178), (74, 128, 226), (126, 107, 214), (255, 150, 185)

# name: (kind, painter). The kind decides which places in the furniture it fits.
THINGS = {
    "red book": ("book", book(RED)), "blue book": ("book", book(BLUE)), "yellow book": ("book", book(YELLOW)),
    "green book": ("book", book(GREEN)),
    "red shirt": ("laundry", partial(shirt, (255, 122, 107))), "green shirt": ("laundry", partial(shirt, GREEN)),
    "purple sock": ("laundry", partial(sock, PURPLE)), "pink sock": ("laundry", partial(sock, PINK)),
    "star block": ("toy", block((255, 122, 107), "star")), "heart block": ("toy", block((92, 168, 245), "heart")),
    "ball": ("toy", ball),
    "brown teddy": ("teddy", partial(teddy, (205, 139, 84))), "blue teddy": ("teddy", partial(teddy, (128, 160, 214))),
    "pink pillow": ("pillow", pillow((255, 170, 190))), "mint pillow": ("pillow", pillow((130, 214, 190))),
    "teal mug": ("mug", partial(mug, TEAL)), "red mug": ("mug", partial(mug, RED)),
    "red shoes": ("shoes", partial(shoes, RED)), "blue shoes": ("shoes", partial(shoes, BLUE)),
    "plate": ("plate", plate),
    "apple": ("fruit", partial(fruit, RED)), "orange": ("fruit", partial(fruit, ORANGE)),
    "duck": ("duck", duck),
    "green alien": ("alien", partial(alien, (140, 216, 104))), "pink alien": ("alien", partial(alien, PINK)),
    "red rocket": ("rocket", partial(rocket, RED)), "blue rocket": ("rocket", partial(rocket, BLUE)),
    "orange planet": ("planet", partial(planet, ORANGE, (255, 226, 150))),
    "teal planet": ("planet", partial(planet, TEAL, PINK)),
    "orange fish": ("fish", partial(fish, (255, 140, 66))), "purple fish": ("fish", partial(fish, PURPLE)),
    "pink shell": ("shell", partial(shell, PINK)), "yellow shell": ("shell", partial(shell, YELLOW)),
    "red starfish": ("starfish", partial(starfish, (255, 122, 107))),
    "purple starfish": ("starfish", partial(starfish, (176, 140, 236))),
    "green egg": ("egg", partial(egg, GREEN)), "purple egg": ("egg", partial(egg, PURPLE)),
    "green dino": ("dino", partial(dino, (120, 200, 110))), "blue dino": ("dino", partial(dino, (104, 170, 226))),
    "bone": ("bone", bone),
    "green potion": ("potion", partial(potion, (120, 214, 96))), "purple potion": ("potion", partial(potion, (170, 110, 226))),
    "pumpkin": ("pumpkin", pumpkin),
    "white ghost": ("ghost", partial(ghost, WHITE)), "lilac ghost": ("ghost", partial(ghost, (214, 196, 250))),
    "red lollipop": ("lollipop", partial(lollipop, RED)), "teal lollipop": ("lollipop", partial(lollipop, TEAL)),
    "pink cupcake": ("cupcake", partial(cupcake, PINK)), "yellow cupcake": ("cupcake", partial(cupcake, (255, 226, 130))),
    "red gummy bear": ("gummy bear", partial(gummy, RED)), "green gummy bear": ("gummy bear", partial(gummy, (132, 206, 92))),
    "coins": ("coins", coins),
    "green bottle": ("bottle", partial(bottle, (110, 190, 130))), "blue bottle": ("bottle", partial(bottle, (110, 170, 226))),
    "red parrot": ("parrot", partial(parrot, RED)), "green parrot": ("parrot", partial(parrot, GREEN)),
    "ruby crown": ("crown", partial(crown, RED)), "sapphire crown": ("crown", partial(crown, BLUE)),
    "red shield": ("shield", partial(shield, RED)), "blue shield": ("shield", partial(shield, BLUE)),
    "green dragon": ("dragon", partial(dragon, (112, 196, 120))), "red dragon": ("dragon", partial(dragon, (240, 110, 96))),
    "red penguin": ("penguin", partial(penguin, RED)), "teal penguin": ("penguin", partial(penguin, TEAL)),
    "red mitten": ("mitten", partial(mitten, RED)), "blue mitten": ("mitten", partial(mitten, BLUE)),
}


@lru_cache(None)
def picture(name, tidy, flip=False):
    """The thing's picture; its ground point is at ANCHOR."""
    p = Pen(150, 170, *ANCHOR, flip)
    THINGS[name][1](p, tidy)
    return p.done()


@lru_cache(None)
def body(name):
    """The space the untidied thing takes up on the screen, around its ground point."""
    return picture(name, False).get_bounding_rect(min_alpha=128).move(-ANCHOR[0], -ANCHOR[1])

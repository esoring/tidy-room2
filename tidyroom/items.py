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

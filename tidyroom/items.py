"""The things to tidy: how each one looks lying around and put away.

Every painter draws around (0, 0), the point where the thing touches the ground.
"""
from .art import INK, WHITE, Pen, dark, heart, iso, light, oval, rounded, shift, smooth, star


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


def shirt(p, tidy):
    c = (255, 122, 107)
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


def sock(p, tidy):
    c = (126, 107, 214)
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


def teddy(p, tidy):
    c, belly = (205, 139, 84), (250, 220, 170)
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


def mug(p, tidy):
    c = (74, 190, 178)
    p.shadow(shift(oval(0, -3, 21, 10), 4, 3))
    p.line(oval(20, -23, 11, 11), INK, 12)
    p.line(oval(20, -23, 11, 11), c, 5)
    body = oval(0, -39, 18, 8, 0, 180, 0)[:1] + [(-18, -8)] + oval(0, -8, 18, 8, 0, 180, 0) + [(18, -39)]
    p.soft(body, c, 6, 0, [(heart(-3, -20, 7), WHITE)])
    p.shape(oval(0, -39, 18, 8), light(c), [(oval(0, -36, 14, 6), (110, 62, 50))], line=3)


# name, kind, painter, start (x, y, z in the room)
ITEMS = [
    ("red book", "book", book((236, 92, 88)), (2.6, 0, 2.35)),
    ("blue book", "book", book((74, 128, 226)), (3.65, 0, 2.2)),
    ("yellow book", "book", book((255, 193, 66)), (.38, .8, 1.5)),
    ("shirt", "laundry", shirt, (2.7, 0, 2.95)),
    ("first sock", "laundry", sock, (1.45, 0, 3.72)),
    ("second sock", "laundry", sock, (3.0, .7, 1.45)),
    ("star block", "toy", block((255, 122, 107), "star"), (1.45, 0, 3.15)),
    ("heart block", "toy", block((92, 168, 245), "heart"), (3.72, 0, 1.25)),
    ("ball", "toy", ball, (3.68, 0, 3.6)),
    ("teddy", "teddy", teddy, (1.75, 0, 2.55)),
    ("pillow", "pillow", pillow((255, 170, 190)), (3.45, 0, 2.8)),
    ("mug", "mug", mug, (2.95, 0, 3.65)),
]

# where each kind belongs; a slot takes any one thing of its kind
SLOTS = {
    "book": [(2.12, 1.8, .16), (2.25, 1.8, .16), (2.38, 1.8, .16)],
    "laundry": [(.5, .47, 3.45), (.36, .5, 3.61), (.68, .5, 3.55)],
    "toy": [(.36, .3, 2.65), (.62, .3, 2.6), (.72, .24, 2.82)],
    "teddy": [(2.6, .7, 1.05)],
    "pillow": [(2.95, .6, .36)],
    "mug": [(.42, .8, 1.95)],
}


def picture(painter, tidy):
    p = Pen(150, 170, 75, 130)
    painter(p, tidy)
    return p.done()

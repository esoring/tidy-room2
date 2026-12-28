"""The furniture of the later worlds. It joins FURNITURE, so import FURNITURE from here to have all of it."""
import math

from .art import INK, WHITE, dark, disc, heart, iso, light, oval, rounded, shift, smooth, star
from .furniture import (FURNITURE, GOLD, INSIDE, METAL, MINT, PURPLE, RED, STONE, WOOD, YELLOW, _kind, bands, crate, crate_front,
                        dome, flat, floor_shadow, front, legs, on_wall, quad, rack, tub, tub_front)
from .themed_items import stroke

GREEN = (110, 190, 110)
SOIL = (134, 90, 74)
SAND = (248, 214, 150)


def slab(c, w, d, h, paint=lambda: [], r=8, top=None):
    """A plain block; paint() lists what is drawn on it."""
    def draw(p):
        floor_shadow(p, w, d)
        p.box(0, 0, 0, w, h, d, c, r=r, top=top, paint=paint())
    return draw


def lying(y, x, z, rx, rz):
    """A flat round shape on a surface."""
    return flat(lambda a, b: iso(a, y, b), x, z, rx, rz)


def rail(c):
    """A board on the wall with three pegs."""
    def draw(p):
        p.box(0, 2.02, 0, 1.9, 2.16, .08, c, r=5)
        for x in (.35, .95, 1.55):
            p.soft(oval(*iso(x, 2.07, .08), 7, 7), GOLD, 2, 2, line=3)
    return draw


def bin_of(c, r, h, inside=INSIDE, narrow=.85, paint=lambda: []):
    """A round bin: its back and its front."""
    return (lambda p: tub(p, r, h, inside)), (lambda p: tub_front(p, r, h, c, narrow, paint()))


def box_of(c, w, d, mark=WHITE, inside=INSIDE):
    return (lambda p: crate(p, c, w, d, inside)), (lambda p: crate_front(p, c, w, d, mark))


# ---- farm and garden
def hen_house(p):
    c = (226, 110, 92)
    floor_shadow(p, 1.7, .8)
    f = front(.8)
    p.box(0, 0, 0, 1.7, .4, .8, c, r=6, top=(250, 220, 130), paint=[([f(x, 0), f(x, .4)], WHITE, 4) for x in (.02, 1.68)] + [
        ([f(a, 0), f(b, .4)], WHITE, 5) for a, b in ((.1, .8), (.8, .1), (.9, 1.6), (1.6, .9))] + [
        ([iso(x, .4, z), iso(x + .15, .4, z + .06)], (226, 180, 90), 3) for x, z in ((.2, .2), (.6, .5), (1.0, .15), (1.3, .6), (.3, .65))])


def carrot_bed():
    return [([iso(x, .22, z) for x, z in ((.07, .07), (1.53, .07), (1.53, .83), (.07, .83))], SOIL)] + [
        ([iso(.15, .22, z), iso(1.45, .22, z)], dark(SOIL, .3), 6) for z in (.2, .45, .7)]


def sunflower(p):
    p.shadow(shift(disc(.28, 0, .28, .2), 6, 4))
    x, y = iso(.28, 0, .28)
    stroke(p, [(x, y - 30), (x + 5, y - 150)], GREEN, 7)
    for s, h in ((-1, 70), (1, 95)):
        p.soft(smooth([(x + 2, y - h), (x + s * 24, y - h - 20), (x + s * 40, y - h - 8), (x + s * 22, y - h + 6)]), GREEN, 2, 3, line=3)
    for i in range(14):
        a = i * math.tau / 14
        p.soft(oval(x + 5 + 29 * math.cos(a), y - 160 + 29 * math.sin(a), 13, 7, math.degrees(a)), YELLOW, 1, 2, line=3)
    p.soft(oval(x + 5, y - 160, 22, 22), (150, 96, 70), 3, 4)
    for s in (-1, 1):
        p.shape(oval(x + 5 + s * 8, y - 163, 3, 4), WHITE, line=0)
    p.line(oval(x + 5, y - 156, 7, 5, 0, 20, 160), WHITE, 3)
    p.soft(rounded([(x - 24, y - 38), (x + 24, y - 38), (x + 17, y + 4), (x - 17, y + 4)], 5), (120, 170, 226), 6, 1)


def flower_steps(p):
    c = (240, 224, 236)
    floor_shadow(p, 1.7, 1.0)
    p.box(0, 0, 0, 1.7, .55, .45, c, r=5)
    p.box(0, 0, .45, 1.7, .28, 1.0, c, r=5, paint=[(heart(*front(1.0)(x, .14), 8), (255, 150, 185)) for x in (.3, .85, 1.4)])


def burrow(p):
    x, y = iso(.8, 0, .7)
    p.shadow(oval(x + 8, y + 5, 112, 54))
    p.soft(oval(x, y - 18, 110, 34, 0, 180, 360) + oval(x, y, 110, 52, 0, 0, 180), GREEN, 8, 7, [
        (oval(x + a, y + b, 4, 3), WHITE) for a, b in ((-70, 8), (60, 20), (10, 34), (82, -8), (-30, 24))])
    p.shape(oval(x - 56, y + 14, 21, 12), dark(SOIL, .3))


def potting_table(p):
    floor_shadow(p, 1.6, .8, 45)
    legs(p, 1.6, .8, .56)
    p.box(.06, .2, .06, 1.54, .27, .74, light(WOOD, .2), r=4)
    p.box(0, .54, 0, 1.6, .63, .8, (150, 206, 170), r=6)


# ---- robots, music, sports
def charger(p):
    c = (104, 116, 176)
    floor_shadow(p, 1.8, .9)
    f = front(.12)
    p.box(0, 0, 0, 1.8, 1.0, .12, c, r=10, paint=[([f(x + a, y) for a, y in ((.1, .92), (-.08, .62), (.02, .62), (-.06, .36), (.14, .7), (.03, .7))], YELLOW) for x in (.45, 1.35)])
    p.box(0, 0, .12, 1.8, .16, .9, METAL, r=8, paint=[(lying(.16, x, .52, .3, .3), (140, 240, 190)) for x in (.45, 1.35)]
          + [(lying(.16, x, .52, .2, .2), WHITE) for x in (.45, 1.35)])


def peg_board(p):
    dots = [(flat(on_wall, .15 + i * .2, 1.42 + j * .2, .025, .025), dark((150, 160, 206), .3)) for i in range(9) for j in range(5)]
    p.shape(rounded(quad(on_wall, 0, 1.3, 1.9, 2.36), 10), (150, 160, 206), dots)


def stage(p):
    c = (190, 96, 110)
    floor_shadow(p, 1.8, 1.3)
    p.box(0, 0, 0, 1.8, .26, 1.3, c, r=6, top=(232, 170, 110), paint=[(oval(*iso(x, .13, 1.3), 6, 6), YELLOW) for x in (.2, .55, .9, 1.25, 1.6)] + [
        (oval(*iso(1.8, .13, z), 6, 6), YELLOW) for z in (.25, .65, 1.05)] + [([iso(0, .26, z), iso(1.8, .26, z)], (206, 142, 88), 3) for z in (.32, .65, .98)])


def piano(p):
    c = (92, 82, 116)
    floor_shadow(p, 1.7, .8)
    p.box(0, 0, 0, 1.7, 1.15, .4, c, r=8, paint=[(quad(front(.4), .15, .75, 1.55, 1.05), light(c, .15))])
    p.box(0, .5, .4, 1.7, .64, .8, c, r=5, paint=[([iso(x, .64, z) for x, z in ((.08, .5), (1.62, .5), (1.62, .8), (.08, .8))], WHITE)] + [
        ([iso(.08 + i * .11, .64, .5), iso(.08 + i * .11, .64, .8)], (170, 160, 190), 2) for i in range(1, 14)] + [
        ([iso(.08 + i * .11, .64, .5), iso(.08 + i * .11, .64, .66)], INK, 7) for i in (1, 2, 4, 5, 6, 8, 9, 11, 12, 13)])
    for x in (.05, 1.55):
        p.box(x, 0, .68, x + .1, .5, .78, c, r=3)
    p.shape(quad(front(.42), .55, .8, 1.15, 1.2), WHITE, [([front(.42)(.6, y), front(.42)(1.1, y)], (150, 140, 170), 2) for y in (.88, .98, 1.08)], line=3)


def hoop(p):
    p.shape(rounded(quad(on_wall, 0, 1.45, 1.3, 2.4), 8), WHITE, [
        (q, RED, 6) for q in ([on_wall(.4, 1.65), on_wall(.4, 2.05), on_wall(.9, 2.05), on_wall(.9, 1.65), on_wall(.4, 1.65)],)])
    x, y = iso(.65, 1.62, .26)
    for i in range(7):
        a = i * math.pi / 6
        p.line([(x + 34 * math.cos(a), y + 15 * math.sin(a)), (x + 20 * math.cos(a + .5), y + 42 + 8 * math.sin(a))], WHITE, 3)
    ring = oval(x, y, 35, 16)
    p.line(ring, INK, 11)
    p.line(ring, (255, 130, 60), 5)


# ---- pizza
def pizza_oven(p):
    c = (226, 130, 100)
    floor_shadow(p, 1.7, 1.3)
    p.box(0, 0, 0, 1.7, .46, 1.3, STONE, r=6, top=(236, 226, 220))
    x, y = iso(.8, .46, .42)
    bricks = [([(x - 100, y - 18 - i * 22), (x + 100, y - 18 - i * 22)], dark(c, .2), 3) for i in range(4)]
    bricks += [([(x - 80 + i * 26 + (j % 2) * 13, y - 18 - j * 22), (x - 80 + i * 26 + (j % 2) * 13, y + 4 - j * 22)], dark(c, .2), 3) for i in range(8) for j in range(5)]
    p.soft(dome(x, y, 78, 92, 30), c, 10, 5, bricks)
    p.soft(rounded([(x - 12, y - 116), (x + 12, y - 116), (x + 12, y - 84), (x - 12, y - 84)], 3), STONE, 4, 2)
    p.shape(dome(x - 14, y + 14, 34, 42, 9), (84, 50, 66), [(smooth([(x - 14, y - 22), (x + 6, y + 14), (x - 34, y + 14)]), (255, 150, 60)),
                                                            (smooth([(x - 14, y - 6), (x - 4, y + 16), (x - 24, y + 16)]), (255, 226, 110))])


# ---- egypt
def altar(p):
    c = (240, 206, 140)
    floor_shadow(p, 1.7, 1.1)
    f = front(1.1)
    p.box(0, 0, 0, 1.7, .2, 1.1, c, r=4, paint=[([f(x, .04), f(x + .06, .16), f(x + .12, .04)], (110, 170, 226), 4) for x in (i * .24 + .1 for i in range(7))])
    p.box(.15, .2, 0, 1.55, .42, .6, c, r=4, paint=[(oval(*front(.6)(x, .31), 6, 6), RED) for x in (.4, .85, 1.3)])


def tomb(p):
    c = (236, 186, 90)
    floor_shadow(p, 1.6, .6)
    f = front(.6)
    p.box(0, 0, 0, 1.6, 1.35, .6, c, r=10, paint=[(rounded(quad(f, .12, .1, 1.48, 1.22), 10), (90, 62, 80)), (quad(f, .12, .1, 1.48, .2), (120, 86, 96))]
          + [([f(x, 1.24), f(x, 1.34)], (74, 128, 226), 8) for x in (i * .2 + .1 for i in range(8))])
    p.box(-.03, 1.35, 0, 1.63, 1.46, .64, (110, 170, 226), r=4)


def obelisk(p):
    c = (240, 206, 140)
    floor_shadow(p, .6, .6)
    p.box(0, 0, 0, .6, .16, .6, c, r=4)
    x, y = iso(.3, .16, .3)
    left = [(x - 24, y - 150), (x, y - 138), (x, y + 24), (x - 34, y + 6)]
    p.shape([(x - 24, y - 150), (x, y - 186), (x + 24, y - 150), (x + 34, y + 6), (x, y + 24), (x - 34, y + 6)], dark(c), [
        (left, c), ([(x - 24, y - 150), (x, y - 186), (x, y - 138)], GOLD), ([(x + 24, y - 150), (x, y - 186), (x, y - 138)], dark(GOLD)),
        ([(x - 14, y - 100), (x - 14, y - 84)], (110, 170, 226), 6), (oval(x - 15, y - 60, 6, 7), RED), ([(x - 24, y - 36), (x - 8, y - 28)], (110, 170, 226), 5)])


# ---- camping
def tent(p):
    c = (255, 160, 84)
    floor_shadow(p, 1.8, 1.5)
    p.box(0, 0, 0, 1.8, .05, 1.5, (120, 176, 206), r=8)
    a, b = iso(.1, .05, .75), iso(1.7, .05, .75)
    r0, r1 = iso(.1, 1.05, .38), iso(1.7, 1.05, .38)
    p.shape(rounded([a, b, iso(1.7, .05, .02), r1, r0], 4), c, [([r0, r1, b, a], light(c, .15)), ([r1, b, iso(1.7, .05, .02)], dark(c, .3)),
            ([r1, ((b[0] * 2 + iso(1.7, .05, .02)[0]) / 3, (b[1] * 2 + iso(1.7, .05, .02)[1]) / 3), iso(1.7, .05, .25)], (90, 60, 80)),
            ([r0, r1], dark(c, .4), 3), ([r1, b], dark(c, .4), 3), ([iso(.9, 1.05, .38), iso(.9, .05, .75)], dark(c, .2), 3)])


def campfire(p):
    x, y = iso(.45, 0, .45)
    p.shape(oval(x, y, 62, 32), (120, 100, 110), line=0)
    for i in range(10):
        a = i * math.tau / 10
        p.soft(oval(x + 54 * math.cos(a), y + 27 * math.sin(a), 13, 9), STONE, 2, 2, line=3)
    for dx in (-1, 1):
        stroke(p, [(x - dx * 32, y + 10), (x + dx * 20, y - 14)], (150, 100, 70), 11)
    p.soft(smooth([(x + 2, y - 96), (x + 26, y - 52), (x + 28, y - 16), (x, y + 2), (x - 28, y - 16), (x - 20, y - 50), (x - 8, y - 56)]), (255, 130, 60), 3, 2,
           [(smooth([(x, y - 62), (x + 14, y - 30), (x, y - 2), (x - 16, y - 24)]), (255, 222, 100))])


# ---- fairy forest
def moss(p):
    x, y = iso(.75, 0, .75)
    p.shadow(oval(x + 7, y + 5, 104, 52))
    p.soft(oval(x, y - 10, 102, 48, 0, 180, 360) + oval(x, y, 102, 50, 0, 0, 180), (126, 196, 106), 6, 6, [
        (oval(x + 80 * math.cos(i * 2.4) * (i / 12) ** .5, y - 8 + 38 * math.sin(i * 2.4) * (i / 12) ** .5, 9, 5), (160, 218, 126)) for i in range(12)])


def mushroom_house(p):
    c = (236, 92, 88)
    x, y = iso(.6, 0, .55)
    p.shadow(oval(x + 8, y + 20, 104, 54))
    p.soft(smooth([(x - 40, y - 84), (x + 40, y - 84), (x + 54, y + 4), (x, y + 26), (x - 54, y + 4)]), (255, 240, 214), 9, 4)
    p.soft(dome(x - 14, y + 16, 17, 46, 6), (190, 126, 80), 4, 2, [(oval(x - 4, y - 8, 3, 3), YELLOW)])
    p.shape(oval(x + 28, y - 32, 13, 14), (255, 232, 140), [([(x + 28, y - 50), (x + 28, y - 14)], (190, 126, 80), 4), ([(x + 10, y - 32), (x + 46, y - 32)], (190, 126, 80), 4)])
    p.soft(dome(x, y - 78, 90, 86, 24), c, 9, 7, [(oval(x + a, y - b, r, r * .85), WHITE) for a, b, r in ((-46, 100, 14), (-6, 134, 17), (42, 104, 13), (0, 82, 9), (66, 84, 8), (-72, 80, 8))])


# ---- circus and beach
def ring_podium():
    f = front(.8)
    return [(quad(f, x, 0, x + .24, .34), WHITE) for x in (.24, .72, 1.2, 1.68)] + [(star(*iso(x, .34, .4), 24, 1.6), YELLOW) for x in (.5, 1.42)]


def popcorn(p):
    c = (236, 92, 88)
    floor_shadow(p, .9, .7)
    f = front(.7)
    p.box(.03, .1, .03, .87, .6, .67, c, r=5, paint=[(quad(f, x, .1, x + .12, .6), WHITE) for x in (.13, .37, .61)])
    p.box(.06, .6, .06, .84, 1.2, .64, (214, 240, 250), r=4)
    for i in range(24):
        x, z = .14 + (i * 7 % 10) * .066, .64
        p.shape(oval(*iso(x, .66 + (i * 3 % 5) * .06, z), 8, 7), (255, 244, 200) if i % 3 else (255, 224, 130), line=2)
    p.box(0, 1.2, 0, .9, 1.32, .7, c, r=6)
    p.soft(oval(*iso(.45, 1.4, .35), 12, 11), YELLOW, 3, 3)
    p.soft(oval(*iso(.2, .1, .7), 16, 17), METAL, 3, 3, [(oval(*iso(.2, .1, .7), 5, 5), INK)])


def sandcastle(p):
    x, y = iso(.8, 0, .7)
    p.shadow(oval(x + 7, y + 6, 116, 58))
    p.soft(oval(x, y, 114, 54), SAND, 4, 5)
    for dx, dy, r, h in ((0, -22, 30, 92), (-46, -10, 21, 58), (46, -10, 21, 58)):
        a, b = x + dx, y + dy
        p.soft([(a - r, b - h), (a + r, b - h)] + oval(a, b, r * 1.12, r * .4, 0, 0, 180), SAND, 7, 0, [(rounded([(a - 5, b - h * .6), (a + 5, b - h * .6), (a + 5, b - h * .35), (a - 5, b - h * .35)], 4), (190, 140, 100))])
        for k in (-1, 0, 1):
            p.soft(rounded([(a + k * r * .7 - 6, b - h - 11), (a + k * r * .7 + 6, b - h - 11), (a + k * r * .7 + 6, b - h + 4), (a + k * r * .7 - 6, b - h + 4)], 2), SAND, 2, 1, line=3)
    p.line([(x, y - 122), (x, y - 156)], INK, 4)
    p.shape([(x, y - 156), (x + 26, y - 148), (x, y - 138)], RED, line=3)


def parasol(p):
    p.shadow(shift(disc(.5, 0, .5, .45), 8, 5))
    x, y = iso(.5, 0, .5)
    stroke(p, [(x, y), (x, y - 160)], WHITE, 6)
    wedge = [([(x, y - 214), (x + a, y - 128), (x + b, y - 128)], WHITE) for a, b in ((-58, -22), (22, 58))]
    p.soft(oval(x, y - 138, 92, 74, 0, 180, 360) + oval(x, y - 138, 92, 20, 0, 0, 180), (255, 122, 107), 8, 6, wedge)
    p.soft(oval(x, y - 214, 6, 6), YELLOW, 1, 1, line=3)
    p.soft(oval(x, y, 26, 12), SAND, 3, 3)


# ---- garage and airport
def car_park():
    return [([iso(x, .1, .1), iso(x, .1, 1.7)], WHITE, 6) for x in (.06, 1.05, 2.04)] + [([iso(.06, .1, .9), iso(2.04, .1, .9)], WHITE, 6)]


def petrol_pump(p):
    c = (236, 92, 88)
    floor_shadow(p, .7, .5)
    f = front(.5)
    p.box(0, 0, 0, .7, 1.25, .5, c, r=10, paint=[(rounded(quad(f, .1, .75, .6, 1.12), 5), WHITE), ([f(.18, 1.0), f(.5, 1.0)], INK, 4),
          ([f(.18, .88), f(.4, .88)], RED, 4), (star(*f(.35, .4), 14), WHITE)])
    a, b = iso(.7, 1.0, .3), iso(.7, .5, .15)
    hose = smooth([a, (a[0] + 24, a[1] + 6), (b[0] + 26, b[1] + 20), b, (b[0] + 18, b[1] + 8), (a[0] + 16, a[1] + 18)])[:28]
    p.line(hose, INK, 6)


def runway():
    c = (104, 104, 134)
    return [([iso(x, .08, z) for x, z in ((.06, .06), (2.04, .06), (2.04, 1.44), (.06, 1.44))], c)] + [
        ([iso(x, .08, .75), iso(x + .22, .08, .75)], WHITE, 7) for x in (.15, .6, 1.05, 1.5)] + [
        (oval(*iso(x, .08, z), 4, 3), YELLOW) for x in (.2, .6, 1.0, 1.4, 1.8) for z in (.14, 1.36)]


def luggage_cart(p):
    floor_shadow(p, 1.9, .7)
    p.box(0, .14, 0, 1.9, .28, .7, (255, 180, 80), r=6, top=METAL)
    p.box(0, .28, 0, .08, .9, .7, (255, 180, 80), r=5)
    for x in (.3, 1.55):
        q = iso(x, .1, .72)
        p.soft(oval(*q, 14, 15), (84, 76, 104), 2, 2, [(oval(*q, 5, 5), METAL)])


def tower(p):
    x, y = iso(.45, 0, .45)
    p.shadow(oval(x + 7, y + 4, 56, 28))
    p.soft([(x - 24, y - 130), (x + 24, y - 130)] + oval(x, y, 36, 16, 0, 0, 180), WHITE, 8, 0, [([(x - 50, y - a), (x + 50, y - a)], RED, 12) for a in (30, 80)])
    p.soft([(x - 48, y - 168), (x + 48, y - 168), (x + 30, y - 126), (x - 30, y - 126)], (130, 200, 236), 8, 2, [([(x + a, y - 170), (x + a * .6, y - 124)], WHITE, 4) for a in (-24, 0, 24)])
    p.soft(oval(x, y - 168, 52, 16, 0, 180, 360) + oval(x, y - 168, 52, 10, 0, 0, 180), RED, 4, 3)
    p.line([(x, y - 184), (x, y - 206)], INK, 4)
    p.soft(oval(x, y - 208, 6, 6), YELLOW, 1, 1, line=3)


# ---- christmas
def christmas_tree(p):
    x, y = iso(.6, 0, .6)
    c = (78, 160, 104)
    p.shadow(oval(x + 8, y + 4, 84, 40))
    p.box(.5, 0, .5, .7, .3, .7, (150, 100, 70), r=3)
    for a, h, w in ((-24, 74, 86), (-74, 68, 68), (-122, 62, 48)):
        edge = [(x + w - i * w / 4, y + a + (10 if i % 2 else 0) + 12 * math.sin(i * math.pi / 8)) for i in range(9)]
        p.soft(rounded([(x, y + a - h)] + edge, 6), c, 9, 4)
    p.soft(star(x, y - 192, 20), GOLD, 2, 2)
    for a, b in ((-62, -10), (64, -8), (-46, -62), (48, -60), (0, -134)):
        p.shape(oval(x + a, y + b, 5, 5), (255, 236, 130), line=2)


def sleigh(p):
    c = (226, 84, 84)
    floor_shadow(p, 1.8, .8)
    for z in (.1, .78):
        run = [iso(0, .08, z), iso(1.7, .08, z), iso(1.92, .18, z), iso(1.9, .32, z)]
        stroke(p, run, GOLD, 6)
    p.box(.05, .14, 0, 1.7, .4, .8, c, r=12, top=(150, 60, 74), paint=[([front(.8)(.1, .33), front(.8)(1.65, .33)], GOLD, 5)])
    p.box(0, .14, 0, .16, .92, .8, c, r=16)


def cookie_tray():
    return [(lying(.3, x, .35, .22, .22), WHITE) for x in (.32, .85, 1.38)] + [([front(.7)(.05, .15), front(.7)(1.65, .15)], (110, 180, 120), 9)]


# ---- pets and art
def cat_tree(p):
    c = (206, 176, 226)
    floor_shadow(p, 1.5, .8)
    p.box(0, 0, 0, 1.5, .1, .8, c, r=8)
    for x, h in ((.25, .95), (1.15, .5)):
        a, b = iso(x, .1, .4), iso(x, h, .4)
        stroke(p, [a, b], (240, 214, 170), 17)
        for i in range(1, int(h * 10)):
            t = i / (h * 10)
            p.line([(a[0] - 8, a[1] + (b[1] - a[1]) * t), (a[0] + 8, a[1] + (b[1] - a[1]) * t - 3)], (214, 180, 130), 2)
        p.box(x - .28, h, .1, x + .28, h + .1, .7, c, r=12)
    x, y = iso(1.35, .5, .72)
    p.line([(x, y), (x, y + 22)], INK, 3)
    p.soft(oval(x, y + 28, 7, 7), RED, 2, 2, line=3)


def dog_bed(p):
    c = (110, 170, 226)
    x, y = iso(.8, 0, .7)
    p.shadow(oval(x + 7, y + 5, 112, 56))
    p.soft(oval(x, y - 22, 108, 48, 0, 180, 360) + oval(x, y, 108, 50, 0, 0, 180), c, 7, 6, [(heart(x - 48, y + 28, 9), WHITE)])
    p.shape(oval(x, y - 20, 84, 34), light(c, .75))


def easel(p):
    x, y = iso(.4, 0, .4)
    p.shadow(oval(x + 6, y + 2, 50, 24))
    for a in (-38, 38, 0):
        stroke(p, [(x + a * .2, y - 166), (x + a, y + 10 - (18 if not a else 0))], WOOD, 7)
    p.box(.05, .5, .38, .75, .58, .56, WOOD, r=3)
    f = front(.46)
    p.shape(rounded(quad(f, .02, .58, .78, 1.3), 4), WHITE, [(flat(f, .28, .8, .16, .13), RED), (flat(f, .55, .95, .13, .13), YELLOW),
            (flat(f, .3, 1.12, .14, .08), (110, 170, 226)), ([f(.1, .68), f(.4, .62), f(.72, .7)], GREEN, 9)])


# ---- japan and the wild west
def sushi_table():
    return [([iso(x, .34, z) for x, z in ((.12, .12), (1.58, .12), (1.58, .98), (.12, .98))], (96, 70, 84))] + [
        (lying(.34, x, z, .24, .2), (150, 206, 170)) for x in (.48, 1.22) for z in (.33, .78)]


def shrine(p):
    c = (232, 84, 74)
    floor_shadow(p, 1.7, .9)
    p.box(0, 0, 0, 1.7, .16, .9, STONE, r=5)
    for x in (.12, 1.44):
        p.box(x, .16, .05, x + .14, 1.36, .19, c, r=4)
    p.box(.05, 1.06, .07, 1.65, 1.16, .17, c, r=3)
    p.box(-.1, 1.34, .02, 1.8, 1.48, .24, dark(c, .1), r=8, top=(84, 70, 100))
    p.shape(rounded(quad(front(.18), .7, 1.14, 1.0, 1.36), 3), GOLD, line=3)


def paper_lamp(p):
    p.shadow(shift(disc(.25, 0, .25, .18), 6, 4))
    x, y = iso(.25, 0, .25)
    stroke(p, [(x, y), (x, y - 70)], (120, 84, 80), 7)
    p.soft(oval(x, y, 24, 11), (120, 84, 80), 3, 3)
    p.soft(oval(x, y - 108, 34, 42), (255, 150, 110), 7, 5, [(oval(x, y - 108, w, 42), (255, 196, 150), 3) for w in (12, 24)])
    for a in (-150, -68):
        p.soft(rounded([(x - 16, y + a - 5), (x + 16, y + a - 5), (x + 16, y + a + 5), (x - 16, y + a + 5)], 3), (84, 70, 100), 3, 1, line=3)


def cactus_box():
    return [([iso(x, .3, z) for x, z in ((.07, .07), (1.63, .07), (1.63, .53), (.07, .53))], (236, 190, 120))] + [
        ([front(.6)(x, .04), front(.6)(x, .26)], (150, 92, 70), 4) for x in (.3, .6, .9, 1.2, 1.5)]


def saloon_door(p):
    c = (206, 140, 86)
    p.box(0, 0, 0, 1.5, 1.9, .16, c, r=6, paint=[(quad(front(.16), .14, 0, 1.36, 1.74), (92, 62, 80))])
    for x in (.16, .76):
        f = front(.2)
        p.shape(rounded([f(x, .5), f(x + .58, .5), f(x + .58, 1.25), f(x + .29, 1.38), f(x, 1.25)], 8), light(c, .15), [
            ([f(x + .08, y), f(x + .5, y)], dark(c, .15), 5) for y in (.65, .78, .91, 1.04, 1.17)])
    p.shape(star(*front(.17)(.75, 1.6), 13), GOLD, line=3)


# ---- heroes, monsters and games
def podium(p):
    floor_shadow(p, 1.8, .7)
    for x, h, c, n in ((0, .26, (110, 170, 226), 2), (.6, .46, GOLD, 1), (1.2, .16, (255, 150, 110), 3)):
        f = front(.7)
        p.box(x, 0, 0, x + .6, h, .7, c, r=5, paint=[(star(*f(x + .3, h / 2), 9 if n == 1 else 6), WHITE)])


def monster_den(p):
    c = (128, 110, 160)
    x, y = iso(.85, 0, .5)
    p.shadow(oval(x + 8, y + 26, 122, 58))
    p.soft(smooth([(x - 112, y + 14), (x - 92, y - 62), (x - 36, y - 104), (x + 40, y - 98), (x + 96, y - 54), (x + 112, y + 24), (x + 30, y + 60), (x - 50, y + 58)]), c, 12, 8)
    p.shape(smooth([(x - 82, y + 28), (x - 70, y - 40), (x - 10, y - 70), (x + 54, y - 40), (x + 72, y + 34), (x, y + 52)]), (66, 48, 88))
    for a in (-46, -16, 16, 44):
        p.shape([(x + a - 10, y - 58 + abs(a) * .35), (x + a + 10, y - 58 + abs(a) * .35), (x + a, y - 36 + abs(a) * .35)], WHITE, line=3)
    for s, b in ((-1, -84), (1, -84)):
        p.shape(oval(x + s * 34, y + b, 13, 13), (255, 240, 150), [(oval(x + s * 34, y + b, 4, 9), INK)])


def claw_machine(p):
    c = (255, 130, 170)
    floor_shadow(p, 1.0, .9)
    p.box(0, 0, 0, 1.0, .5, .9, c, r=8, paint=[(quad(front(.9), .2, .1, .6, .36), (90, 50, 90)), (oval(*front(.9)(.8, .3), 7, 7), YELLOW)])
    p.box(.05, .5, .05, .95, 1.4, .85, (190, 226, 250), r=4)
    x, y = iso(.5, 1.36, .45)
    p.line([(x, y), (x, y + 26)], INK, 4)
    p.line([(x - 13, y + 44), (x - 9, y + 28), (x + 9, y + 28), (x + 13, y + 44)], INK, 5)


def claw_front(p):
    c = (255, 130, 170)
    f, g = front(.85), lambda z, y: iso(.95, y, z)
    for face in (quad(f, .05, .5, .95, 1.4), quad(g, .05, .5, .85, 1.4)):
        p.shape(face, (220, 244, 255, 60))
    p.line([f(.2, .9), f(.36, 1.24)], WHITE, 5)
    p.box(0, 1.4, 0, 1.0, 1.66, .9, c, r=8, paint=[(star(*front(.9)(x, 1.53), 9), YELLOW) for x in (.2, .5, .8)])


def arcade(p):
    c = (110, 96, 190)
    floor_shadow(p, .9, .8)
    p.box(0, 0, 0, .9, .75, .8, c, r=6, paint=[(star(*front(.8)(.45, .4), 20), YELLOW)])
    p.box(0, .75, 0, .9, 1.7, .4, c, r=6)
    f = front(.4)
    p.shape(rounded(quad(f, .1, .86, .8, 1.42), 6), (40, 40, 80), [(quad(f, .2, .92, .32, 1.0), (140, 240, 160)), (quad(f, .5, .92, .62, 1.0), (140, 240, 160)),
            (star(*f(.45, 1.25), 8), WHITE), (quad(f, .3, 1.08, .42, 1.14), RED)])
    p.shape(rounded(quad(f, .06, 1.48, .84, 1.66), 4), (255, 150, 185), line=3)
    x, y = iso(.25, .76, .6)
    p.line([(x, y), (x, y - 18)], INK, 5)
    p.soft(oval(x, y - 22, 7, 7), RED, 2, 2, line=3)
    for a, col in ((.5, YELLOW), (.68, MINT)):
        p.soft(oval(*iso(a, .77, .6), 7, 5), col, 1, 2, line=3)


# ---- autumn, mine, bugs, unicorns
def leaf_pile(p):
    x, y = iso(.8, 0, .7)
    p.shadow(oval(x + 7, y + 5, 112, 54))
    cols = ((236, 130, 70), (250, 184, 80), (214, 96, 80), (190, 130, 80))
    p.soft(oval(x, y - 14, 106, 38, 0, 180, 360) + oval(x, y, 106, 48, 0, 0, 180), cols[0], 6, 6)
    for i in range(42):
        a, r = i * 2.4, (i / 42) ** .5
        q = (x + 98 * r * math.cos(a), y - 6 + 42 * r * math.sin(a))
        p.shape(oval(*q, 13, 6, i * 47), cols[i % 4], line=2)


def autumn_tree(p):
    p.shadow(shift(disc(.4, 0, .4, .32), 8, 5))
    x, y = iso(.4, 0, .4)
    stroke(p, [(x, y), (x, y - 100)], (150, 104, 80), 18)
    stroke(p, [(x, y - 62), (x + 26, y - 96)], (150, 104, 80), 8)
    for dx, dy, r, c in ((-34, -112, 34, (236, 130, 70)), (36, -116, 32, (250, 184, 80)), (0, -152, 40, (226, 106, 76)), (2, -112, 30, (250, 160, 74))):
        p.soft(oval(x + dx, y + dy, r, r * .9), c, 6, 7)
    for dx, dy in ((-46, 6), (34, 12), (54, -6)):
        p.shape(oval(x + dx, y + dy, 8, 4, dx), (250, 184, 80), line=2)


def mine_cart_front(p):
    crate_front(p, (150, 156, 186), 1.3, .8, GOLD)
    for x in (.3, 1.0):
        q = iso(x, .02, .82)
        p.soft(oval(*q, 17, 18), (100, 92, 120), 3, 3, [(oval(*q, 6, 6), METAL)])


def crystals(p):
    x, y = iso(.5, 0, .5)
    p.shadow(oval(x + 7, y + 4, 70, 34))
    for dx, h, w, c, t in ((-30, 78, 17, (176, 140, 236), -18), (32, 88, 18, (110, 200, 236), 16), (0, 130, 23, (255, 150, 200), 0), (-12, 48, 13, (110, 226, 190), -8)):
        a, b = x + dx, y + 8 - abs(dx) * .3
        s = t * h / 60
        p.shape([(a - w, b), (a - w + s, b - h + 22), (a + s * 1.2, b - h), (a + w + s, b - h + 22), (a + w, b), (a, b + 9)], c, [
            ([(a - w, b), (a - w + s, b - h + 22), (a + s * 1.2, b - h), (a + s, b - h + 28), (a, b + 9)], light(c, .4))])


def giant_leaf(p):
    x, y = iso(.95, 0, .75)
    p.shadow(oval(x + 8, y + 8, 128, 58))
    pts = smooth([(x - 126, y + 18), (x - 84, y - 34), (x, y - 54), (x + 84, y - 40), (x + 128, y - 10), (x + 80, y + 34), (x, y + 50), (x - 80, y + 44)])
    c = (130, 204, 110)
    p.soft(pts, c, 4, 8, [([(x - 126, y + 18), (x, y), (x + 128, y - 12)], light(c, .45), 6)] + [
        ([(x + a, y + 6 - a * .1), (x + a + 34, y + 6 - a * .1 + s * 44)], light(c, .35), 4) for a in (-80, -30, 20, 60) for s in (-1, 1)])


def honeycomb():
    f, out = front(.8), []
    for i in range(6):
        for j in range(2):
            cx, cy = .2 + i * .27 + (j % 2) * .13, .14 + j * .2
            out.append(([f(cx + .12 * math.cos(a), cy + .11 * math.sin(a)) for a in (k * math.tau / 6 + math.pi / 6 for k in range(6))], (226, 146, 50)))
    return out


def giant_flower(p):
    p.shadow(shift(disc(.45, 0, .45, .3), 8, 5))
    x, y = iso(.45, 0, .45)
    stroke(p, [(x, y), (x - 5, y - 60), (x, y - 120)], GREEN, 10)
    p.soft(smooth([(x - 2, y - 30), (x + 34, y - 62), (x + 56, y - 46), (x + 30, y - 24)]), GREEN, 2, 3)
    for i in range(6):
        a = i * math.tau / 6 + .5
        p.soft(oval(x + 36 * math.cos(a), y - 142 + 34 * math.sin(a), 28, 21, math.degrees(a)), (255, 150, 185) if i % 2 else (255, 184, 210), 3, 4)
    p.soft(oval(x, y - 142, 23, 22), YELLOW, 4, 4)


def cloud(p):
    x, y = iso(.95, 0, .7)
    p.shadow(oval(x + 6, y + 16, 122, 50))
    puffs = ((-88, 0, 34), (-52, -20, 40), (0, -28, 44), (54, -20, 40), (90, 2, 33), (46, 18, 38), (-6, 24, 40), (-54, 18, 36))
    for grow, c in ((5, INK), (0, (206, 220, 246))):
        for a, b, r in puffs:
            p.shape(oval(x + a, y + b, r + grow, r * .72 + grow), c, line=0)
    for a, b, r in puffs:
        p.shape(oval(x + a - 4, y + b - 6, r - 3, r * .72 - 4), WHITE, line=0)


def rainbow_arch(p):
    x, y = iso(1.0, 0, .25)
    for k, c in enumerate((RED, (255, 170, 84), YELLOW, GREEN, (92, 168, 245), PURPLE)):
        r = 104 - k * 11
        pts = [(x + r * math.cos(a), y - 6 + r * math.cos(a) * .5 - r * 1.2 * math.sin(a)) for a in (math.pi * i / 40 for i in range(41))]
        if k == 0:
            p.line(pts, INK, 22)
        p.line(pts, INK if k == 5 else c, 19)
        p.line(pts, c, 13)
    for s in (-1, 1):
        for a, b, r in ((-20, 4, 20), (18, 6, 18), (0, -8, 24)):
            p.soft(oval(x + s * 78 + a, y + s * 38 + b, r, r * .75), WHITE, 4, 4)


row3, row4 = (.35, .95, 1.55), (.28, .73, 1.18, 1.63)
veg = slab(WOOD, 1.6, .9, .22, carrot_bed)
hang = lambda thing, y: {thing: [(x, y, .08) for x in row3]}
on_shelf = lambda thing: {thing: [(x, 1.8, .17) for x in row3]}


def kind_of_bin(label, thing, slots, h, *parts):
    back, face = parts
    return _kind(label, *slots[0], h, back, front=face, slots={thing: slots[1]})


FURNITURE.update({
    "hen house": _kind("Hen house", 1.7, .8, .5, hen_house, slots={"chick": [(.35, .38, .4), (.85, .38, .4), (1.35, .38, .4)]}),
    "carrot bed": _kind("Carrot bed", 1.6, .9, .3, veg, slots={"carrot": [(x, .14, z) for z in (.25, .65) for x in (.4, 1.15)]}),
    "sunflower": _kind("Sunflower", .56, .56, 1.8, sunflower),
    "flower steps": _kind("Flower steps", 1.7, 1.0, .7, flower_steps, slots={"tulips": [(.45, .55, .22), (1.2, .55, .22), (.45, .28, .72), (1.2, .28, .72)]}),
    "burrow": _kind("Bunny burrow", 1.6, 1.4, .5, burrow, slots={"bunny": [(1.1, .24, .35), (.95, .1, .95)]}),
    "potting table": _kind("Potting table", 1.6, .8, .8, potting_table, slots={"watering can": [(.4, .63, .4), (1.2, .63, .4)]}),
    "charger": _kind("Robot charger", 1.8, .9, 1.1, charger, slots={"robot": [(.45, .16, .52), (1.35, .16, .52)]}),
    "peg board": _kind("Gear board", 1.9, .06, 2.45, peg_board, "wall", slots={"gear": [(.4, 1.6, .03), (.95, 1.6, .03), (1.5, 1.6, .03)]}),
    "guitar wall": _kind("Guitar wall", 1.9, .08, 2.3, rail((170, 110, 76)), "wall", slots=hang("guitar", 1.24)),
    "stage": _kind("Stage", 1.8, 1.3, .4, stage, slots={"drum": [(.45, .26, .4), (1.35, .26, .4), (.9, .26, .9)]}),
    "piano": _kind("Piano", 1.7, .8, 1.3, piano, "floor wall"),
    "pizza oven": _kind("Pizza oven", 1.7, 1.3, 1.5, pizza_oven, "floor wall", slots={"pizza": [(.45, .46, 1.0), (1.25, .46, 1.0)]}),
    "bread basket": kind_of_bin("Bread basket", "bread", ((.96, .96), [(.6, .32, .3), (.32, .32, .6), (.6, .38, .6)]), .6,
                                *bin_of((226, 160, 92), .48, .36, paint=lambda: bands(.48, .36, dark((226, 160, 92), .2), .6, .25))),
    "ball cage": kind_of_bin("Ball box", "sports ball", ((1.3, .8), [(.4, .28, .28), (.95, .28, .28), (.45, .22, .56), (.95, .22, .56)]), .6,
                             *box_of((92, 146, 240), 1.3, .8)),
    "trophy shelf": _kind("Trophy shelf", 1.9, .34, 2.2, rack((226, 110, 100)), "wall", slots=on_shelf("trophy")),
    "hoop": _kind("Basketball hoop", 1.3, .4, 2.5, hoop, "wall"),
    "altar": _kind("Golden altar", 1.7, 1.1, .6, altar, slots={"golden cat": [(.5, .42, .3), (1.2, .42, .3), (.85, .2, .86)]}),
    "tomb": _kind("Mummy tomb", 1.6, .6, 1.6, tomb, "floor wall", slots={"mummy": [(.48, .16, .5), (1.12, .16, .5)]}),
    "obelisk": _kind("Obelisk", .6, .6, 1.9, obelisk, "floor wall"),
    "tent": _kind("Tent", 1.8, 1.5, 1.2, tent, slots={"backpack": [(.45, .05, 1.1), (1.25, .05, 1.1)]}),
    "camp table": _kind("Camp table", 1.6, .7, .5, slab((150, 176, 130), 1.6, .7, .34), slots={"lantern": [(.3, .34, .35), (.8, .34, .35), (1.3, .34, .35)]}),
    "campfire": _kind("Campfire", .95, .95, 1.0, campfire),
    "moss": _kind("Mossy patch", 1.5, 1.5, .3, moss, slots={"mushroom": [(.75, .04, .3), (.3, .04, .75), (1.15, .04, .7), (.75, .04, 1.1)]}),
    "mushroom house": _kind("Mushroom house", 1.5, 1.5, 1.8, mushroom_house, "floor wall", slots={"gnome": [(1.2, 0, .95), (.75, 0, 1.3)]}),
    "circus podium": _kind("Circus podium", 1.92, .8, .5, slab((236, 92, 88), 1.92, .8, .34, ring_podium), slots={"seal": [(.5, .34, .4), (1.42, .34, .4)]}),
    "club tub": kind_of_bin("Juggling tub", "juggling clubs", ((.8, .8), [(.55, .3, .28), (.28, .3, .55), (.5, .3, .52)]), .7,
                            *bin_of((110, 170, 226), .4, .44, paint=lambda: bands(.4, .44, WHITE, .65, .25))),
    "popcorn": _kind("Popcorn cart", .9, .7, 1.6, popcorn, "floor wall"),
    "cool box": kind_of_bin("Cool box", "ice pop", ((1.2, .8), [(.35, .24, .26), (.85, .24, .26), (.4, .2, .56), (.88, .2, .56)]), .6,
                            *box_of((150, 206, 240), 1.2, .8, WHITE, (226, 246, 255))),
    "sandcastle": _kind("Sandcastle", 1.6, 1.5, 1.3, sandcastle, slots={"crab": [(1.35, .02, .75), (.72, .02, 1.3)]}),
    "parasol": _kind("Parasol", 1.0, 1.0, 1.9, parasol),
    "car park": _kind("Car park", 2.1, 1.8, .3, slab((130, 130, 160), 2.1, 1.8, .1, car_park),
                      slots={"car": [(.55, .1, .5), (1.55, .1, .5), (.55, .1, 1.35), (1.55, .1, 1.35)]}),
    "tyre stack": _kind("Tyre stack", .8, .8, .3, slab(WOOD, .8, .8, .1), slots={"tyre": [(.4, .1 + i * .17, .4) for i in range(3)]}),
    "petrol pump": _kind("Petrol pump", .8, .5, 1.5, petrol_pump, "floor wall"),
    "runway": _kind("Runway", 2.1, 1.5, .2, slab(STONE, 2.1, 1.5, .08, runway), slots={"plane": [(.6, .08, .45), (1.6, .08, .5), (1.05, .08, 1.1)]}),
    "luggage cart": _kind("Luggage cart", 1.9, .7, 1.1, luggage_cart, slots={"suitcase": [(.5, .28, .35), (1.05, .28, .35), (1.6, .28, .35)]}),
    "control tower": _kind("Control tower", .9, .9, 1.9, tower, "floor wall"),
    "christmas tree": _kind("Christmas tree", 1.2, 1.2, 1.9, christmas_tree, "floor wall",
                            slots={"bauble": [(.6, 1.12, .6), (.42, .78, .78), (.8, .72, .4), (.4, .32, .9), (.95, .32, .35), (.68, .34, .68)]}),
    "sleigh": _kind("Sleigh", 1.9, .85, 1.0, sleigh, slots={"present": [(.5, .36, .4), (1.25, .36, .4)]}),
    "cookie tray": _kind("Cookie tray", 1.7, .7, .4, slab((236, 92, 88), 1.7, .7, .3, cookie_tray), slots={"gingerbread man": [(x, .3, .35) for x in (.32, .85, 1.38)]}),
    "cat tree": _kind("Cat tree", 1.5, .8, 1.2, cat_tree, "floor wall", slots={"cat": [(.25, 1.05, .4), (1.15, .6, .4)]}),
    "dog bed": _kind("Dog bed", 1.6, 1.4, .5, dog_bed, slots={"puppy": [(1.05, .14, .5), (.55, .14, .85)]}),
    "paint shelf": _kind("Paint shelf", 1.9, .34, 2.2, rack((240, 224, 236)), "wall", slots={"paint pot": [(x, 1.8, .17) for x in row4]}),
    "gallery": _kind("Gallery wall", 1.9, .08, 2.3, rail((226, 200, 170)), "wall", slots=hang("painting", 1.54)),
    "easel": _kind("Easel", .8, .8, 1.6, easel, "floor wall"),
    "sushi table": _kind("Sushi table", 1.7, 1.1, .5, slab((226, 90, 84), 1.7, 1.1, .34, sushi_table),
                         slots={"sushi": [(x, .34, z) for z in (.33, .78) for x in (.48, 1.22)]}),
    "shrine": _kind("Lucky shrine", 1.7, .9, 1.7, shrine, "floor wall", slots={"lucky cat": [(.5, .16, .55), (1.2, .16, .55)]}),
    "paper lamp": _kind("Paper lantern", .5, .5, 1.6, paper_lamp),
    "hat rack": _kind("Hat rack", 1.9, .34, 2.2, rack((170, 110, 76)), "wall", slots=on_shelf("cowboy hat")),
    "cactus box": _kind("Cactus box", 1.7, .6, .4, slab((206, 140, 96), 1.7, .6, .3, cactus_box), slots={"cactus": [(.3, .28, .3), (.85, .28, .3), (1.4, .28, .3)]}),
    "saloon door": _kind("Saloon door", 1.5, .25, 2.0, saloon_door, "floor wall"),
    "mask wall": _kind("Mask wall", 1.9, .08, 2.3, rail((110, 96, 190)), "wall", slots=hang("mask", 1.62)),
    "podium": _kind("Hero podium", 1.8, .7, .6, podium, slots={"hero": [(.9, .46, .35), (.3, .26, .35), (1.5, .16, .35)]}),
    "monster den": _kind("Monster den", 1.7, 1.4, 1.1, monster_den, slots={"monster": [(1.15, 0, .75), (.65, 0, .85)]}),
    "slime tub": kind_of_bin("Slime tub", "slime", ((1.0, 1.0), [(.68, .3, .32), (.32, .3, .68), (.6, .3, .6)]), .7,
                             *bin_of((150, 126, 206), .5, .4, (120, 200, 120), paint=lambda: [(star(*iso(.5, .06, .9), 12), WHITE)])),
    "game shelf": _kind("Game shelf", 1.9, .34, 2.2, rack((110, 96, 190)), "wall", slots=on_shelf("game pad")),
    "claw machine": _kind("Claw machine", 1.0, .9, 1.8, claw_machine, "floor wall", claw_front, {"pixel heart": [(.55, .56, .3), (.3, .56, .55), (.55, .56, .6)]}),
    "arcade": _kind("Arcade machine", .9, .8, 1.8, arcade, "floor wall"),
    "leaf pile": _kind("Leaf pile", 1.6, 1.4, .4, leaf_pile, slots={"hedgehog": [(1.15, .16, .45), (.5, .16, .9), (1.0, .06, .95)]}),
    "acorn basket": kind_of_bin("Acorn basket", "acorn", ((.84, .84), [(.58, .24, .28), (.28, .24, .58), (.42, .28, .42), (.55, .26, .55)]), .5,
                                *bin_of((190, 136, 84), .42, .34, paint=lambda: bands(.42, .34, (240, 190, 120), .6, .25))),
    "autumn tree": _kind("Autumn tree", .8, .8, 1.8, autumn_tree),
    "mine cart": _kind("Mine cart", 1.3, .8, .7, box_of((150, 156, 186), 1.3, .8)[0], front=mine_cart_front,
                       slots={"gem": [(.4, .3, .28), (.95, .3, .28), (.42, .26, .56), (.95, .26, .56)]}),
    "helmet shelf": _kind("Helmet shelf", 1.9, .34, 2.2, rack((150, 126, 120)), "wall", slots=on_shelf("helmet")),
    "crystals": _kind("Crystals", 1.0, 1.0, 1.2, crystals),
    "giant leaf": _kind("Giant leaf", 1.9, 1.5, .5, giant_leaf, slots={"ladybird": [(1.35, .1, .45), (.6, .1, .95), (1.25, .02, 1.1)]}),
    "beehive": _kind("Honeycomb", 1.7, .8, .6, slab((255, 200, 90), 1.7, .8, .44, honeycomb), slots={"bee": [(.35, .44, .4), (.87, .44, .4), (1.4, .44, .4)]}),
    "giant flower": _kind("Giant flower", .9, .9, 1.7, giant_flower),
    "cloud": _kind("Cloud", 1.9, 1.4, .6, cloud, slots={"unicorn": [(1.4, .18, .6), (.6, .18, .8)]}),
    "star shelf": _kind("Star shelf", 1.9, .34, 2.2, rack((255, 190, 214)), "wall", slots=on_shelf("plush star")),
    "rainbow": _kind("Rainbow", 2.0, .5, 1.6, rainbow_arch, "floor wall"),
})

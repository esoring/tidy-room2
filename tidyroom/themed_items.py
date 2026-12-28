"""The things of the later worlds. They join THINGS, so import THINGS from here to have them all."""
import math
from functools import partial

from .art import INK, WHITE, dark, heart, iso, light, oval, rounded, shift, smooth, star
from .items import BLUE, GREEN, ORANGE, PINK, PURPLE, RED, TEAL, THINGS, YELLOW, eyes, flat_thing, smile

GOLD = (255, 206, 70)
BROWN = (190, 126, 80)
METAL = (176, 186, 214)


def ground(p, tidy, rx, ry=None):
    if not tidy:
        p.shadow(shift(oval(0, 0, rx, ry or rx * .4), 5, 3))


def stroke(p, pts, color, w):
    """A thick line with an outline."""
    p.line(pts, INK, w + 7)
    p.line(pts, color, w)


def critter(p, c, tidy, ears="round", muzzle=None, inner=(255, 190, 200), tail=False):
    """A small animal that sits and looks at you."""
    muzzle = muzzle or light(c, .65)
    ground(p, tidy, 30)
    if tail:
        stroke(p, [(16, -8), (34, -12), (38, -28), (32, -38)], c, 8)
    p.soft(oval(0, -20, 21, 21), c, 4, 4, [(oval(0, -15, 12, 15), muzzle)])
    for s in (-1, 1):
        p.soft(oval(s * 13, -4, 11, 7), c, 2, 2, line=3)
        if ears == "round":
            p.soft(oval(s * 21, -72, 10, 10), c, 2, 2, [(oval(s * 21, -71, 5, 5), inner)])
        elif ears == "pointed":
            p.soft([(s * 7, -72), (s * 25, -90), (s * 27, -58)], c, 1, 2, [([(s * 14, -72), (s * 22, -82), (s * 23, -64)], inner)])
        elif ears == "long":
            p.soft(oval(s * 11, -92, 8, 24, s * 9), c, 2, 2, [(oval(s * 11, -92, 3.5, 16, s * 9), inner)])
    p.soft(oval(0, -56, 27, 22), c, 4, 5, [(oval(0, -48, 13, 9), muzzle)])
    if ears == "flop":
        for s in (-1, 1):
            p.soft(oval(s * 25, -56, 8, 17, s * -14), dark(c, .25), 2, 2)
    eyes(p, 0, -60, 11)
    p.shape(oval(0, -52, 4.5, 3.2), INK, line=0)
    smile(p, 0, -48, 5)


def chick(p, tidy):
    c = (255, 218, 92)
    ground(p, tidy, 22)
    for s in (-1, 1):
        p.line([(s * 7, -6), (s * 8, 1), (s * 13, 2)], (255, 140, 66), 4)
    p.soft(oval(0, -24, 22, 21), c, 4, 5)
    p.soft(oval(-14, -22, 8, 11, 20), dark(c, .1), 2, 2, line=3)
    p.line([(0, -44), (3, -52)], INK, 4)
    eyes(p, 3, -30, 8, 2.8)
    p.shape([(-2, -25), (9, -25), (3, -17)], (255, 140, 66), line=3)


def carrot(p, tidy):
    ground(p, tidy, 18)
    for a in (-24, 0, 24):
        p.soft(oval(a * .5, -62, 5, 15, a), GREEN, 1, 2, line=3)
    p.soft(smooth([(-15, -44), (0, -50), (15, -44), (9, -20), (0, 0), (-9, -20)]), (255, 146, 58), 4, 2,
           [([(-14, -34), (-2, -34)], dark(ORANGE, .2), 3), ([(3, -22), (12, -22)], dark(ORANGE, .2), 3)])


def robot(c, p, tidy):
    ground(p, tidy, 28)
    for s in (-1, 1):
        p.soft(rounded([(s * 5, -12), (s * 18, -12), (s * 20, 1), (s * 4, 1)], 3), METAL, 2, 2, line=3)
        stroke(p, [(s * 20, -36), (s * 31, -24)], METAL, 6)
    p.soft(rounded([(-20, -44), (20, -44), (20, -10), (-20, -10)], 6), c, 6, 3,
           [(rounded([(-11, -36), (11, -36), (11, -20), (-11, -20)], 4), WHITE), (heart(0, -28, 6), RED)])
    p.line([(0, -84), (0, -94)], INK, 4)
    p.soft(oval(0, -96, 6, 6), YELLOW, 1, 1, line=3)
    p.soft(rounded([(-25, -84), (25, -84), (25, -48), (-25, -48)], 9), light(c, .3), 6, 4)
    for s in (-1, 1):
        p.shape(oval(s * 11, -68, 8, 8), WHITE, [(oval(s * 11 + 1, -67, 4, 4.5), INK)], line=3)
    p.line([(-8, -55), (8, -55)], INK, 3)


def gear(c, p, tidy):
    f = flat_thing(tidy)
    mid, pts = (0, .26), []
    for i in range(32):
        r = .25 if i % 4 < 2 else .19
        a = i * math.tau / 32
        pts.append(f(mid[0] + r * math.cos(a), mid[1] + r * math.sin(a)))
    if not tidy:
        p.shadow(shift(pts, 4, 6))
    hole = [f(mid[0] + .08 * math.cos(a), mid[1] + .08 * math.sin(a)) for a in (i * math.tau / 24 for i in range(24))]
    p.soft(rounded(pts, 2), c, 3, 4, [(hole, dark(c, .55))])


def guitar(c, p, tidy):
    f = flat_thing(tidy)
    turn = (lambda x, y: f(x, y)) if tidy else (lambda x, y: f((y - .4) * .7, .28 + x * .9))
    body = smooth([turn(*q) for q in ((0, 0), (.19, .06), (.17, .2), (.11, .28), (.14, .4), (0, .46), (-.14, .4), (-.11, .28), (-.17, .2), (-.19, .06))])
    if not tidy:
        p.shadow(shift(body, 4, 7))
    stroke(p, [turn(0, .4), turn(0, .82)], BROWN, 8)
    p.soft(body, c, 4, 4)
    p.shape(oval(*turn(0, .27), 7, 6), dark(c, .6), line=2)
    p.line([turn(0, .12), turn(0, .8)], WHITE, 2)
    stroke(p, [turn(0, .8), turn(0, .9)], dark(BROWN, .3), 11)


def drum(p, tidy):
    ground(p, tidy, 34)
    side = oval(0, -40, 31, 13, 0, 180, 0) + oval(0, -8, 31, 13, 0, 0, 180)
    zig = [(-31 + i * 9, -34 + (26 if i % 2 else 6)) for i in range(8)]
    p.soft(side, RED, 8, 0, [(zig, WHITE, 4)])
    p.shape(oval(0, -40, 31, 13), WHITE)
    for a, b in (((-20, -62), (4, -42)), ((24, -60), (4, -40))):
        stroke(p, [a, b], BROWN, 4)
        p.soft(oval(*a, 6, 6), YELLOW, 1, 1, line=3)


def tulips(c, p, tidy):
    ground(p, tidy, 24)
    for x, y in ((-13, -58), (13, -60), (0, -72)):
        p.line([(x * .4, -26), (x, y)], INK, 8)
        p.line([(x * .4, -26), (x, y)], GREEN, 3)
        p.soft(smooth([(x - 9, y - 14), (x - 4, y - 8), (x, y - 16), (x + 4, y - 8), (x + 9, y - 14), (x + 8, y + 3), (x - 8, y + 3)], 4), c, 2, 2, line=3)
    p.soft(rounded([(-19, -28), (19, -28), (13, 1), (-13, 1)], 4), (226, 130, 84), 5, 1)
    p.soft(rounded([(-22, -33), (22, -33), (21, -23), (-21, -23)], 3), (226, 130, 84), 4, 2, line=3)


def watering_can(p, tidy):
    c = (110, 190, 226)
    ground(p, tidy, 32)
    p.line(oval(18, -26, 16, 16), INK, 11)
    p.line(oval(18, -26, 16, 16), c, 5)
    stroke(p, [(-14, -12), (-38, -44)], c, 8)
    p.soft(oval(-41, -47, 11, 7, 40), light(c), 2, 2, line=3)
    p.soft(rounded([(-21, -40), (19, -40), (22, 0), (-24, 0)], 6), c, 6, 2, [(star(-1, -20, 9), WHITE)])


def pizza(p, tidy):
    ground(p, tidy, 38, 18)
    p.shape(oval(0, -3, 38, 19), dark((226, 160, 92)))
    p.shape(oval(0, -8, 38, 19), (236, 176, 104), [(oval(0, -8, 31, 15), (255, 214, 100))] + [
        (oval(x, y, 6, 4), RED) for x, y in ((-14, -12), (6, -16), (16, -6), (-4, -4), (-20, -4))] + [
        (oval(x, y, 3, 2), GREEN) for x, y in ((-4, -13), (10, -10), (-12, -5), (4, -1))])


def bread(p, tidy):
    c = (232, 166, 92)
    ground(p, tidy, 34)
    cuts = [([(x, -30), (x + 9, -18)], light(c, .6), 5) for x in (-20, -5, 10)]
    p.soft(smooth([(-34, -14), (-24, -31), (0, -35), (24, -31), (34, -14), (24, -1), (-24, -1)]), c, 4, 6, cuts)


def sports_ball(kind, p, tidy):
    ground(p, tidy, 27)
    c = WHITE if kind == "foot" else (255, 146, 70)
    if kind == "foot":
        paint = [(star(0, -27, 10, rot=0), INK)] + [(oval(23 * math.cos(a), -27 + 23 * math.sin(a), 8, 7), INK) for a in (math.radians(-90 + i * 72) for i in range(5))]
    else:
        paint = [([(-28, -27), (28, -27)], INK, 3), ([(0, -56), (0, 2)], INK, 3), (oval(-32, -27, 18, 24), INK, 3), (oval(32, -27, 18, 24), INK, 3)]
    p.soft(oval(0, -27, 26, 26), c, 5, 6, paint)


def trophy(p, tidy):
    ground(p, tidy, 22)
    for s in (-1, 1):
        p.line(oval(s * 19, -56, 10, 11), INK, 10)
        p.line(oval(s * 19, -56, 10, 11), GOLD, 4)
    p.box(-.11, 0, -.11, .11, .11, .11, BROWN, r=3, line=3)
    stroke(p, [(0, -12), (0, -34)], GOLD, 6)
    p.soft([(-21, -74), (21, -74)] + oval(0, -52, 18, 22, 0, 0, 180), GOLD, 6, 2, [(star(0, -56, 10), WHITE)])
    p.shape(oval(0, -74, 21, 6), light(GOLD), line=3)


def golden_cat(p, tidy):
    ground(p, tidy, 22)
    stroke(p, [(12, -4), (27, -8), (27, -22)], GOLD, 6)
    p.soft(smooth([(0, -52), (15, -34), (18, -2), (-18, -2), (-15, -34)]), GOLD, 5, 2)
    for s in (-1, 1):
        p.soft([(s * 3, -72), (s * 16, -92), (s * 18, -62)], GOLD, 1, 1, line=3)
    p.soft(oval(0, -62, 18, 16), GOLD, 4, 3)
    for s in (-1, 1):
        p.line([(s * 3, -64), (s * 8, -67), (s * 15, -64)], INK, 3)
        p.shape(oval(s * 8, -63, 2.6, 3), INK, line=0)
    p.shape(rounded([(-15, -47), (15, -47), (17, -38), (-17, -38)], 3), BLUE, [(oval(0, -42, 4, 4), RED)], line=3)


def mummy(p, tidy):
    c = (250, 240, 214)
    ground(p, tidy, 24)
    for s in (-1, 1):
        p.soft(oval(s * 9, -4, 9, 6), c, 2, 2, line=3)
        stroke(p, [(s * 15, -32), (s * 27, -44)], c, 9)
    wraps = [([(-30, y), (30, y - 7)], dark(c, .22), 3) for y in range(-80, 0, 11)]
    p.soft(smooth([(0, -86), (22, -68), (18, -42), (17, -4), (-17, -4), (-18, -42), (-22, -68)]), c, 5, 3, wraps)
    p.shape(rounded([(-19, -70), (19, -70), (18, -55), (-18, -55)], 5), (84, 66, 90), [
        (oval(s * 8, -62, 5, 5), (255, 232, 120)) for s in (-1, 1)] + [(oval(s * 8, -62, 2, 3), INK) for s in (-1, 1)], line=3)


def lantern(p, tidy):
    ground(p, tidy, 20)
    p.line(oval(0, -62, 15, 17, 0, 180, 360), INK, 5)
    p.shape(rounded([(-15, -52), (15, -52), (17, -10), (-17, -10)], 7), (255, 236, 150), [
        (smooth([(0, -42), (8, -24), (0, -14), (-8, -24)]), (255, 150, 60)), ([(-10, -48), (-10, -14)], WHITE, 4)])
    p.soft(rounded([(-19, -12), (19, -12), (21, 1), (-21, 1)], 4), RED, 4, 2)
    p.soft(rounded([(-12, -63), (12, -63), (18, -50), (-18, -50)], 4), RED, 4, 2)


def backpack(c, p, tidy):
    ground(p, tidy, 28)
    p.line(oval(0, -66, 9, 9, 0, 180, 360), INK, 6)
    p.soft(rounded([(-25, -30), (-19, -62), (19, -62), (25, -30), (24, 0), (-24, 0)], 12), c, 6, 3)
    p.soft(rounded([(-17, -27), (17, -27), (16, -4), (-16, -4)], 6), light(c, .3), 3, 3, [([(-20, -18), (20, -18)], dark(c, .3), 3)], line=3)
    p.shape(rounded([(-20, -50), (20, -50), (18, -36), (-18, -36)], 5), dark(c, .15), [(oval(0, -42, 4, 4), YELLOW)], line=3)


def mushroom(c, p, tidy):
    ground(p, tidy, 24)
    p.soft(smooth([(-10, -34), (10, -34), (13, -2), (-13, -2)]), (255, 240, 214), 4, 2)
    eyes(p, 0, -20, 5, 2.4)
    smile(p, 0, -15, 4)
    cap = oval(0, -32, 31, 32, 0, 180, 360) + oval(0, -32, 31, 9, 0, 0, 180)
    p.soft(cap, c, 5, 5, [(oval(x, y, r, r * .8), WHITE) for x, y, r in ((-14, -42, 6), (6, -50, 7), (18, -36, 5), (-2, -32, 4))])


def gnome(c, p, tidy):
    ground(p, tidy, 24)
    for s in (-1, 1):
        p.soft(oval(s * 9, -3, 10, 6), BROWN, 2, 2, line=3)
    p.soft(smooth([(-13, -42), (13, -42), (20, -6), (-20, -6)]), dark(BLUE, .1) if c == RED else (120, 170, 110), 4, 2)
    p.soft(oval(0, -48, 15, 13), (255, 214, 186), 2, 2, line=3)
    p.soft(smooth([(-15, -46), (0, -38), (15, -46), (10, -22), (0, -12), (-10, -22)]), WHITE, 3, 3, line=3)
    p.shape(oval(0, -46, 5, 4), (255, 170, 160), line=2)
    eyes(p, 0, -52, 7, 2)
    p.soft(smooth([(-19, -54), (2, -100), (19, -54), (0, -58)]), c, 4, 3)


def clubs(p, tidy):
    ground(p, tidy, 22)
    for x, c in ((-13, RED), (13, TEAL), (0, YELLOW)):
        pts = smooth([(x * .5 - 4, 0), (x * .7 - 3, -24), (x - 9, -48), (x, -68), (x + 9, -48), (x * .7 + 3, -24), (x * .5 + 4, 0)])
        p.soft(pts, c, 3, 2, [([(x - 14, -44), (x + 14, -44)], WHITE, 7)], line=3)


def seal(p, tidy):
    c = (130, 150, 196)
    ground(p, tidy, 34)
    p.soft(smooth([(12, -10), (36, -20), (44, -34), (47, -14), (34, 0)]), c, 2, 3)
    p.soft(smooth([(-8, -58), (10, -52), (18, -26), (32, -6), (10, 1), (-22, 0), (-22, -30)]), c, 4, 4, [(oval(-14, -14, 10, 20), light(c, .5))])
    p.soft(oval(-8, -62, 18, 16), c, 3, 3)
    p.soft(oval(-24, -2, 12, 6), c, 2, 2, line=3)
    eyes(p, -10, -65, 7, 2.8)
    p.shape(oval(-11, -58, 4, 3), INK, line=0)
    p.soft(oval(-8, -90, 14, 14), RED, 3, 3, [([(-26, -90), (10, -90)], WHITE, 6)], line=3)


def ice_pop(c, p, tidy):
    ground(p, tidy, 16)
    stroke(p, [(0, -2), (0, -24)], (240, 206, 150), 7)
    p.soft(rounded([(-18, -22), (-18, -76), (18, -76), (18, -22)], 14), c, 5, 3, [
        ([(-30, -40), (30, -40), (30, -10), (-30, -10)], light(c, .55)), ([(-8, -62), (-8, -44)], WHITE, 5)])


def crab(p, tidy):
    c = (255, 120, 96)
    ground(p, tidy, 34)
    for s in (-1, 1):
        for k in (0, 1, 2):
            p.line([(s * 18, -12), (s * (30 + k * 3), -14 + k * 6), (s * (32 + k * 2), -2 + k * 3)], INK, 5)
        stroke(p, [(s * 20, -20), (s * 32, -34)], c, 6)
        p.soft(oval(s * 34, -44, 11, 11), c, 2, 2, [([(s * 34, -44), (s * 30, -60), (s * 40, -60)], INK)])
        p.line([(s * 8, -30), (s * 8, -42)], INK, 5)
        p.shape(oval(s * 8, -44, 5, 6), WHITE, [(oval(s * 8, -43, 2.5, 3), INK)], line=3)
    p.soft(oval(0, -18, 28, 17), c, 4, 5)
    smile(p, 0, -16, 7)


def car(c, p, tidy):
    ground(p, tidy, 42)
    p.soft(smooth([(-22, -26), (-12, -46), (14, -46), (26, -26)], 6), light(c, .2), 3, 2, [
        ([(-16, -28), (-9, -41), (0, -41), (0, -28)], (190, 230, 250)), ([(4, -28), (4, -41), (12, -41), (20, -28)], (190, 230, 250))])
    p.soft(rounded([(-38, -28), (36, -28), (42, -18), (41, -6), (-40, -6)], 7), c, 3, 5, [([(-50, -14), (50, -14)], light(c, .5), 4)])
    p.shape(oval(38, -20, 4, 4), YELLOW, line=2)
    for x in (-22, 22):
        p.shape(oval(x, -6, 11, 11), (70, 62, 88), [(oval(x, -6, 5, 5), METAL)])


def tyre(p, tidy):
    c = (86, 80, 108)
    ground(p, tidy, 34, 17)
    p.soft(oval(0, -20, 33, 16, 0, 180, 360) + oval(0, -4, 33, 16, 0, 0, 180), c, 6, 0, [([(x, -14), (x, 14)], dark(c, .4), 3) for x in (-24, -14, -4, 6, 16, 25)])
    p.shape(oval(0, -20, 33, 16), light(c, .15), [(oval(0, -20, 18, 8), dark(c, .5)), (oval(0, -17, 15, 5), (150, 150, 180))])


def plane(c, p, tidy):
    ground(p, tidy, 38)
    p.soft([(-6, -28), (14, -28), (2, -56), (-10, -56)], dark(c, .15), 2, 2)
    p.soft([(-34, -26), (-22, -26), (-32, -52), (-42, -52)], c, 2, 2)
    p.soft(smooth([(-40, -26), (-10, -34), (28, -34), (44, -22), (28, -10), (-14, -12)]), WHITE, 3, 5, [
        ([(-60, -14), (60, -14)], c, 6)] + [(oval(x, -25, 3.6, 4), (110, 170, 226)) for x in (-12, 0, 12, 24)])
    p.soft([(-4, -18), (16, -18), (-4, 6), (-18, 6)], c, 2, 2)


def suitcase(c, p, tidy):
    ground(p, tidy, 34)
    p.line(rounded([(-9, -44), (-9, -56), (9, -56), (9, -44)], 4), INK, 6)
    p.soft(rounded([(-31, -45), (31, -45), (31, 0), (-31, 0)], 8), c, 6, 4, [
        ([(-18, -50), (-18, 5)], dark(c, .3), 6), ([(18, -50), (18, 5)], dark(c, .3), 6), (star(0, -22, 10), light(c, .7))])


def present(c, p, tidy):
    ground(p, tidy, 34)
    ribbon = WHITE if c != WHITE else RED
    a = [([iso(-.05, .34, -.2), iso(.05, .34, -.2), iso(.05, .34, .2), iso(.05, 0, .2), iso(-.05, 0, .2), iso(-.05, .34, .2)], ribbon),
         ([iso(.2, .34, -.05), iso(-.2, .34, -.05), iso(-.2, .34, .05), iso(.2, .34, .05), iso(.2, 0, .05), iso(.2, 0, -.05)], ribbon)]
    p.box(-.2, 0, -.2, .2, .34, .2, c, r=4, paint=a)
    for s in (-1, 1):
        p.soft(oval(s * 11, -50, 11, 7, s * -24), ribbon, 2, 2, line=3)
    p.soft(oval(0, -46, 5, 5), ribbon, 1, 1, line=3)


def gingerbread(p, tidy):
    c = (206, 138, 84)
    ground(p, tidy, 22)
    pts = smooth([(-10, -46), (-30, -44), (-30, -32), (-13, -30), (-17, -1), (-4, -1), (0, -13), (4, -1), (17, -1), (13, -30), (30, -32), (30, -44), (10, -46)], 5)
    p.soft(pts, c, 3, 3, [(oval(0, -30, 3, 3), RED), (oval(0, -20, 3, 3), GREEN), ([(-28, -46), (-26, -30)], WHITE, 4), ([(28, -46), (26, -30)], WHITE, 4)])
    p.soft(oval(0, -60, 18, 17), c, 3, 3)
    eyes(p, 0, -63, 6, 2.6)
    p.line(oval(0, -57, 7, 5, 0, 15, 165), WHITE, 3)


def bauble(c, p, tidy):
    ground(p, tidy, 20)
    p.soft(oval(0, -21, 20, 20), c, 4, 5, [([(-26, -20), (-13, -14), (0, -20), (13, -14), (26, -20)], WHITE, 5), (oval(-8, -32, 5, 3, -30), WHITE)])
    p.shape(rounded([(-6, -48), (6, -48), (6, -39), (-6, -39)], 2), GOLD, line=3)


def paint_pot(c, p, tidy):
    ground(p, tidy, 24)
    p.soft(oval(0, -38, 22, 9, 0, 180, 0) + oval(0, -7, 22, 9, 0, 0, 180), METAL, 6, 0, [(rounded([(-30, -28), (30, -28), (30, -12), (-30, -12)], 2), WHITE), (star(0, -18, 8), c)])
    p.shape(oval(0, -38, 22, 9), c, line=3)
    p.shape(smooth([(-17, -36), (-8, -34), (-9, -20), (-13, -14), (-17, -20)]), c, line=3)


def painting(kind, p, tidy):
    f = flat_thing(tidy)
    at = lambda a, b: [f(-.27, a), f(.27, a), f(.27, b), f(-.27, b)]
    if not tidy:
        p.shadow(shift(at(0, .46), 5, 7))
    p.shape(rounded(at(0, .46), 4), GOLD)
    ring = lambda x, y, r: [f(x + r * math.cos(a), y + r * math.sin(a)) for a in (i * math.tau / 20 for i in range(20))]
    inside = [f(-.21, .06), f(.21, .06), f(.21, .4), f(-.21, .4)]
    if kind == "sun":
        p.shape(inside, (150, 215, 255), [(ring(.08, .3, .07), YELLOW), (ring(-.1, 0, .17), GREEN), (ring(.14, 0, .14), (120, 200, 120))], line=2)
    else:
        p.shape(inside, (255, 224, 232), [(ring(s * .07, .28, .07), RED) for s in (-1, 1)] + [([f(-.135, .25), f(.135, .25), f(0, .1)], RED)], line=2)


def sushi(c, p, tidy):
    ground(p, tidy, 28, 12)
    p.soft(rounded([(-26, -20), (26, -20), (28, 0), (-28, 0)], 9), WHITE, 3, 4)
    p.soft(smooth([(-32, -16), (-18, -33), (18, -33), (32, -16), (0, -20)]), c, 3, 3, [([(x, -36), (x + 8, -14)], light(c, .6), 4) for x in (-20, -7, 6, 18)])
    p.shape([(-6, -34), (6, -34), (8, 1), (-8, 1)], (62, 84, 70), line=3)
    eyes(p, 0, -10, 15, 2.2)


def lucky_cat(p, tidy):
    critter(p, WHITE, tidy, "pointed", WHITE)
    p.shape(rounded([(-19, -40), (19, -40), (18, -33), (-18, -33)], 3), RED, line=3)
    p.soft(oval(0, -31, 6, 6), GOLD, 1, 1, line=3)
    p.soft(oval(27, -66, 8, 14, 12), WHITE, 2, 2)
    p.shape(oval(-4, -14, 11, 9), GOLD, [([(-10, -14), (2, -14)], dark(GOLD), 3)], line=3)


def cowboy_hat(c, p, tidy):
    ground(p, tidy, 38, 15)
    p.soft(smooth([(-42, -18), (-22, -8), (0, -4), (22, -8), (42, -18), (30, 2), (0, 9), (-30, 2)]), c, 3, 4)
    p.soft(smooth([(-21, -8), (-19, -38), (-8, -44), (0, -36), (8, -44), (19, -38), (21, -8), (0, -2)], 5), c, 5, 2, [([(-26, -13), (0, -7), (26, -13)], RED, 8)])


def cactus(p, tidy):
    c = (110, 186, 110)
    ground(p, tidy, 22)
    stroke(p, [(0, -40), (-19, -42), (-20, -58)], c, 9)
    stroke(p, [(0, -34), (18, -36), (19, -50)], c, 9)
    p.soft(rounded([(-11, -26), (-11, -76), (11, -76), (11, -26)], 11), c, 4, 2, [([(x, -70), (x, -28)], dark(c, .2), 2) for x in (-4, 4)])
    p.soft(oval(2, -78, 8, 6), PINK, 2, 2, line=3)
    p.soft(rounded([(-19, -28), (19, -28), (13, 1), (-13, 1)], 4), (226, 130, 84), 5, 1)


def mask(c, p, tidy):
    f = flat_thing(tidy)
    g = lambda pts: smooth([f(x, y) for x, y in pts], 5)
    pts = g(((-.3, .4), (-.13, .36), (0, .32), (.13, .36), (.3, .4), (.25, .16), (.1, .1), (0, .18), (-.1, .1), (-.25, .16)))
    if not tidy:
        p.shadow(shift(pts, 4, 7))
    p.soft(pts, c, 3, 3, [(g(((s * .05, .24), (s * .13, .31), (s * .22, .29), (s * .14, .19))), WHITE) for s in (-1, 1)])


def hero(c, p, tidy):
    cape = YELLOW if c == RED else RED
    ground(p, tidy, 26)
    p.soft(smooth([(-12, -48), (12, -48), (34, -8), (12, -12), (-12, -10), (-30, -4)], 5), cape, 3, 3)
    for s in (-1, 1):
        p.soft(oval(s * 9, -4, 9, 7), dark(c, .3), 2, 2, line=3)
        stroke(p, [(s * 14, -38), (s * 26, -34), (s * 17, -26)], c, 7)
    p.soft(smooth([(-16, -46), (16, -46), (12, -10), (-12, -10)]), c, 4, 2, [(star(0, -32, 10), WHITE)])
    p.soft(oval(0, -64, 20, 19), (255, 214, 186), 3, 3, [([(-30, -72), (30, -72), (30, -58), (-30, -58)], c), ([(-30, -92), (30, -92), (30, -74), (-30, -74)], (110, 70, 60))])
    for s in (-1, 1):
        p.shape(oval(s * 8, -65, 5, 5), WHITE, [(oval(s * 8, -65, 2.4, 3), INK)], line=0)
    smile(p, 0, -53, 5)


def monster(c, p, tidy):
    ground(p, tidy, 30)
    for s in (-1, 1):
        p.soft([(s * 8, -66), (s * 24, -84), (s * 24, -58)], (255, 236, 190), 1, 1, line=3)
        stroke(p, [(s * 24, -30), (s * 36, -42)], c, 7)
    fur = [((27 if i % 2 else 32) * math.cos(a), -34 + (31 if i % 2 else 37) * math.sin(a)) for i, a in ((i, i * math.tau / 26) for i in range(26))]
    p.soft(rounded(fur, 3), c, 4, 5, [(oval(0, -16, 17, 13), light(c, .5))])
    if c == PURPLE:
        p.shape(oval(0, -46, 14, 14), WHITE, [(oval(1, -45, 6, 7), INK), (oval(-2, -49, 2.4, 2.4), WHITE)], line=3)
    else:
        for x, y in ((-13, -46), (13, -46), (0, -56)):
            p.shape(oval(x, y, 8, 8), WHITE, [(oval(x, y + 1, 3.4, 4), INK)], line=3)
    p.shape(oval(0, -25, 13, 9, 0, 0, 180), INK, [([(-8, -26), (-4, -18), (0, -26)], WHITE), ([(2, -26), (6, -18), (10, -26)], WHITE)], line=2)


def slime(c, p, tidy):
    ground(p, tidy, 30, 12)
    p.soft(smooth([(0, -46), (19, -34), (25, -12), (36, -2), (18, 5), (-18, 5), (-36, -2), (-25, -12), (-19, -34)]), c, 4, 5, [(oval(-10, -32, 5, 7, 25), WHITE)])
    eyes(p, 0, -20, 9, 3.6)
    smile(p, 0, -12, 6)


def gamepad(c, p, tidy):
    ground(p, tidy, 36, 13)
    p.soft(smooth([(-22, -34), (22, -34), (36, -24), (38, -2), (26, 0), (14, -10), (-14, -10), (-26, 0), (-38, -2), (-36, -24)], 6), c, 4, 4, [
        ([(-26, -22), (-12, -22)], WHITE, 6), ([(-19, -29), (-19, -15)], WHITE, 6), (oval(14, -20, 4, 4), YELLOW), (oval(24, -26, 4, 4), WHITE)])


def pixel_heart(p, tidy):
    rows = ("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")
    ground(p, tidy, 22)
    for grow, c in ((5, INK), (0, RED)):
        for j, row in enumerate(rows):
            for i, on in enumerate(row):
                if on == "1":
                    x, y = -28 + i * 8, -54 + j * 8
                    p.shape([(x - grow, y - grow), (x + 8 + grow, y - grow), (x + 8 + grow, y + 8 + grow), (x - grow, y + 8 + grow)],
                            c if grow else (dark(RED) if i + j > 8 or i == 6 else (WHITE if (i, j) == (1, 1) else c)), line=0)


def hedgehog(p, tidy):
    c = (150, 106, 86)
    ground(p, tidy, 32)
    spikes = [((33 if i % 2 else 26) * math.cos(a), -20 + (31 if i % 2 else 25) * math.sin(a)) for i, a in ((i, math.pi + i * math.pi / 18) for i in range(19))]
    p.soft(rounded(spikes + [(24, -2), (-24, -2)], 2), c, 4, 4)
    p.soft(smooth([(-40, -14), (-26, -28), (-8, -26), (-4, -8), (-14, 0), (-30, -4)]), (255, 224, 186), 3, 3)
    p.shape(oval(-39, -14, 4.5, 4), INK, line=0)
    p.shape(oval(-24, -19, 2.8, 3.6), INK, line=0)
    for x in (-14, 14):
        p.soft(oval(x, 0, 8, 5), (255, 224, 186), 1, 1, line=3)


def acorn(p, tidy):
    ground(p, tidy, 20)
    p.soft(smooth([(-18, -32), (18, -32), (15, -12), (0, 0), (-15, -12)]), (226, 156, 88), 4, 3, [(oval(-7, -22, 3, 7, 10), light((226, 156, 88), .6))])
    p.line([(0, -48), (4, -56)], INK, 6)
    p.soft(oval(0, -34, 22, 14, 0, 180, 360) + oval(0, -34, 22, 5, 0, 0, 180), (150, 106, 76), 4, 2, [([(x, -50), (x + 6, -28)], dark((150, 106, 76), .3), 2) for x in (-16, -7, 2, 11)])


def gem(c, p, tidy):
    ground(p, tidy, 24, 10)
    pts = [(-17, -44), (17, -44), (29, -28), (0, 0), (-29, -28)]
    p.shape(rounded(pts, 3), c, [([(-29, -28), (-10, -28), (0, 0)], light(c, .3)), ([(10, -28), (29, -28), (0, 0)], dark(c, .25)),
                                 ([(-17, -44), (-10, -28), (-29, -28)], light(c, .6)), ([(-10, -28), (0, -44), (10, -28)], light(c, .45))])


def miner_helmet(p, tidy):
    ground(p, tidy, 32, 13)
    p.soft(oval(0, -10, 28, 32, 0, 180, 360) + oval(0, -10, 28, 9, 0, 0, 180), YELLOW, 5, 4, [([(0, -46), (0, 2)], dark(YELLOW, .15), 6)])
    p.soft(oval(0, -7, 36, 10, 0, 0, 180) + oval(0, -8, 36, 4, 0, 180, 0)[::1], YELLOW, 4, 2)
    p.soft(oval(0, -26, 10, 10), WHITE, 2, 2, [(oval(0, -26, 5, 5), (255, 236, 130))], line=3)


def ladybird(p, tidy):
    ground(p, tidy, 30)
    for s in (-1, 1):
        p.line([(-22 + s * 5, -26), (-28 + s * 8, -42)], INK, 4)
    p.shape(oval(-22, -17, 13, 13), INK)
    p.soft(oval(5, -20, 27, 21, 0, 180, 360) + oval(5, -20, 27, 19, 0, 0, 180), RED, 4, 5, [([(5, -42), (5, 2)], INK, 4)] + [
        (oval(x, y, 5, 5), INK) for x, y in ((-8, -26), (-9, -11), (18, -28), (20, -12))])
    for y in (-20, -11):
        p.shape(oval(-26, y - 1, 3, 3.4), WHITE, line=0)


def bee(p, tidy):
    ground(p, tidy, 22)
    for s, r in ((-1, -28), (1, 24)):
        p.shape(oval(s * 9 + 2, -48, 10, 17, r), (224, 244, 255), line=3)
    p.shape([(26, -28), (38, -22), (26, -18)], INK, line=2)
    p.soft(oval(0, -23, 28, 19), (255, 212, 80), 3, 5, [([(x, -46), (x, 0)], INK, 8) for x in (4, 19)])
    p.shape(oval(-15, -26, 3, 4), INK, line=0)
    smile(p, -17, -18, 4)
    for x in (-20, -10):
        p.line([(x, -40), (x - 5, -52)], INK, 3)


def unicorn(c, p, tidy):
    ground(p, tidy, 34)
    for y, col in ((-12, c), (-20, YELLOW), (-28, TEAL)):
        stroke(p, [(20, -26), (38, y - 4), (42, y + 14)], col, 4)
    for x in (-14, 13):
        p.soft(rounded([(x - 6, -20), (x + 6, -20), (x + 6, 0), (x - 6, 0)], 3), WHITE, 2, 1, [([(x - 9, -2), (x + 9, -2)], c, 8)], line=3)
    p.soft(oval(0, -28, 24, 16), WHITE, 4, 4)
    p.soft([(-24, -80), (-20, -104), (-13, -78)], GOLD, 2, 1, line=3)
    p.soft(smooth([(-10, -34), (-8, -76), (-24, -82), (-44, -62), (-40, -52), (-24, -54), (-24, -30)]), WHITE, 3, 3)
    for x, y, col in ((-6, -78, c), (-1, -64, YELLOW), (-2, -50, TEAL)):
        p.soft(oval(x, y, 9, 11, -20), col, 2, 2, line=3)
    p.shape(oval(-25, -67, 2.8, 3.8), INK, line=0)
    p.shape(oval(-31, -58, 4, 2.6), (255, 170, 190), line=0)


def plush_star(c, p, tidy):
    ground(p, tidy, 24)
    pts = smooth([(x, y - 30) for x, y in star(0, 0, 36)])
    p.soft(pts, c, 4, 5)
    eyes(p, 0, -32, 8, 3)
    smile(p, 0, -26, 5)
    for s in (-1, 1):
        p.shape(oval(s * 15, -27, 4, 2.6), (255, 160, 150), line=0)


def two(kind, paint, **colors):
    """One kind of thing in several colors."""
    return {f"{name} {kind}": (kind, partial(paint, c)) for name, c in colors.items()}


THINGS.update({
    "chick": ("chick", chick), "carrot": ("carrot", carrot), "drum": ("drum", drum), "watering can": ("watering can", watering_can),
    "pizza": ("pizza", pizza), "bread": ("bread", bread), "football": ("sports ball", partial(sports_ball, "foot")),
    "basketball": ("sports ball", partial(sports_ball, "basket")), "trophy": ("trophy", trophy),
    "golden cat": ("golden cat", golden_cat), "mummy": ("mummy", mummy), "camping lantern": ("lantern", lantern),
    "clubs": ("juggling clubs", clubs), "seal": ("seal", seal), "crab": ("crab", crab), "tyre": ("tyre", tyre),
    "gingerbread man": ("gingerbread man", gingerbread), "lucky cat": ("lucky cat", lucky_cat), "cactus": ("cactus", cactus),
    "pixel heart": ("pixel heart", pixel_heart), "hedgehog": ("hedgehog", hedgehog), "acorn": ("acorn", acorn),
    "miner's helmet": ("helmet", miner_helmet), "ladybird": ("ladybird", ladybird), "bee": ("bee", bee),
    "puppy": ("puppy", lambda p, tidy: critter(p, (226, 170, 112), tidy, "flop", tail=True)),
    "grey puppy": ("puppy", lambda p, tidy: critter(p, (176, 176, 200), tidy, "flop", tail=True)),
    "ginger cat": ("cat", lambda p, tidy: critter(p, (255, 170, 90), tidy, "pointed", tail=True)),
    "black cat": ("cat", lambda p, tidy: critter(p, (104, 96, 130), tidy, "pointed", tail=True)),
    "bunny": ("bunny", lambda p, tidy: critter(p, (240, 226, 220), tidy, "long")),
    "brown bunny": ("bunny", lambda p, tidy: critter(p, (196, 150, 116), tidy, "long")),
    "sun painting": ("painting", partial(painting, "sun")), "heart painting": ("painting", partial(painting, "heart")),
    "salmon sushi": ("sushi", partial(sushi, (255, 150, 110))), "tuna sushi": ("sushi", partial(sushi, (236, 96, 110))),
    "pink unicorn": ("unicorn", partial(unicorn, PINK)), "purple unicorn": ("unicorn", partial(unicorn, PURPLE)),
    **two("robot", robot, teal=TEAL, orange=ORANGE), **two("gear", gear, golden=GOLD, blue=(120, 170, 226)),
    **two("guitar", guitar, red=RED, blue=BLUE), **two("tulips", tulips, red=RED, yellow=YELLOW, pink=PINK),
    **two("backpack", backpack, red=RED, green=GREEN), **two("mushroom", mushroom, red=RED, purple=PURPLE),
    **two("gnome", gnome, red=RED, green=GREEN), **two("ice pop", ice_pop, pink=PINK, orange=ORANGE, green=GREEN),
    **two("car", car, red=RED, blue=BLUE, yellow=YELLOW), **two("plane", plane, red=RED, blue=BLUE),
    **two("suitcase", suitcase, brown=BROWN, teal=TEAL), **two("present", present, red=RED, green=GREEN, blue=BLUE),
    **two("bauble", bauble, red=RED, blue=BLUE, purple=PURPLE), **two("paint pot", paint_pot, red=RED, blue=BLUE, yellow=YELLOW),
    **two("cowboy hat", cowboy_hat, brown=BROWN, black=(104, 90, 116)), **two("mask", mask, red=RED, purple=PURPLE),
    **two("hero", hero, red=RED, blue=BLUE), **two("monster", monster, purple=PURPLE, green=(130, 206, 110)),
    **two("slime", slime, green=(140, 220, 100), pink=PINK), **two("game pad", gamepad, purple=PURPLE, teal=TEAL),
    **two("gem", gem, red=RED, blue=(92, 168, 245), green=(92, 206, 140)), **two("plush star", plush_star, yellow=YELLOW, pink=PINK),
})

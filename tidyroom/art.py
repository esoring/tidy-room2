"""Cartoon drawing: thick ink outlines and flat two-tone shading.

Everything is drawn at triple size and scaled down, which smooths the edges.
Room units: x runs down-right, z runs down-left, y is up.
"""
import math

import pygame

SS = 3
INK = (74, 43, 62)
WHITE = (255, 250, 240)


def iso(x, y, z):
    return (x - z) * 100, (x + z) * 50 - y * 122


def mix(a, b, t):
    return tuple(int(p + (q - p) * t) for p, q in zip(a, b))


def dark(c, t=0.26):
    return mix(c, (76, 36, 110), t)


def light(c, t=0.35):
    return mix(c, (255, 252, 225), t)


def shift(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def oval(cx, cy, rx, ry, rot=0, start=0, end=360):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for i in range(49):
        a = math.radians(start + (end - start) * i / 48)
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out


def disc(x, y, z, r):
    """A flat circle lying in the room."""
    cx, cy = iso(x, y, z)
    return oval(cx, cy, r * 141, r * 71)


def star(cx, cy, r, sx=1.0, rot=-90):
    return [(cx + sx * k * math.cos(a), cy + k * math.sin(a)) for i in range(10)
            for k, a in [(r if i % 2 == 0 else r * 0.52, math.radians(rot + i * 36))]]


def heart(cx, cy, r):
    return [(cx + r * math.sin(t) ** 3, cy - r / 16 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t)))
            for t in (i * math.tau / 32 for i in range(32))]


def smooth(pts, n=8):
    """A closed soft curve through the points."""
    out, m = [], len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def rounded(pts, r):
    """The same polygon with rounded corners."""
    out, m = [], len(pts)
    for i, p in enumerate(pts):
        ends = []
        for q in (pts[i - 1], pts[(i + 1) % m]):
            d = math.dist(p, q) or 1
            k = min(r / d, 0.5)
            ends.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
        a, b = ends
        for j in range(6):
            t = j / 5
            out.append(tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * v + t * t * w for u, v, w in zip(a, p, b)))
    return out


def _bounds(pts):
    x0, y0 = int(min(p[0] for p in pts)) - 1, int(min(p[1] for p in pts)) - 1
    return pygame.Rect(x0, y0, int(max(p[0] for p in pts)) - x0 + 2, int(max(p[1] for p in pts)) - y0 + 2)


class Pen:
    """Draws on a w x h picture; (ox, oy) is where the point (0, 0) sits.

    flip mirrors the drawing, which turns a thing from one wall to the other. The light stays where it is.
    at moves everything drawn from then on; scale is the drawing size before done() brings it to w x h.
    """

    def __init__(self, w, h, ox, oy, flip=False, scale=SS):
        self.size, self.o, self.at = (w, h), (ox, oy), (0, 0)
        self.f, self.scale = -1 if flip else 1, scale
        self.surf = pygame.Surface((int(w * scale), int(h * scale)), pygame.SRCALPHA)

    def done(self):
        return pygame.transform.smoothscale(self.surf, self.size)

    def _px(self, pts):
        (ox, oy), (ax, ay), f, k = self.o, self.at, self.f, self.scale
        return [((f * (x + ax) + ox) * k, (y + ay + oy) * k) for x, y in pts]

    def _line(self, surf, pts, color, w):
        r = w * self.scale / 2
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            d = math.hypot(x1 - x0, y1 - y0)
            if d:
                nx, ny = (y0 - y1) / d * r, (x1 - x0) / d * r
                pygame.draw.polygon(surf, color, [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                                                  (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
        for p in pts:
            pygame.draw.circle(surf, color, p, r)

    def line(self, pts, color=INK, w=4):
        self._line(self.surf, self._px(pts), color, w)

    def shape(self, pts, color, paint=(), line=4, ink=INK):
        """A filled outline. paint is drawn inside it only: (points, color) or (points, color, line width)."""
        pts = self._px(pts)
        box = _bounds(pts).clip(self.surf.get_rect())
        if not box:
            return
        x0, y0, w, h = box
        layer = pygame.Surface((w, h), pygame.SRCALPHA)
        layer.fill(color)
        for points, col, *width in paint:
            q = shift(self._px(points), -x0, -y0)
            if not _bounds(q).inflate(24, 24).colliderect((0, 0, w, h)):
                continue
            if width:
                self._line(layer, q, col, width[0])
            else:
                pygame.draw.polygon(layer, col, q)
        mask = pygame.Surface((w, h), pygame.SRCALPHA)
        mask.fill((255, 255, 255, 0))
        pygame.draw.polygon(mask, (255, 255, 255, 255), shift(pts, -x0, -y0))
        layer.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        self.surf.blit(layer, (x0, y0))
        if line:
            self._line(self.surf, pts + pts[:1], ink, line)

    def soft(self, pts, color, dx=5, dy=6, paint=(), **kw):
        """A round thing: lit from the upper left, with a shadow crescent at the lower right."""
        dx *= self.f
        self.shape(pts, dark(color), [(shift(pts, -dx, -dy), color), *paint], **kw)

    def shadow(self, pts, alpha=60):
        self.shape(pts, (70, 30, 80, alpha), line=0)

    def box(self, x0, y0, z0, x1, y1, z1, color, r=6, line=4, top=None, left=None, right=None, paint=()):
        """A block. Its visible sides are the top, the left (+z) and the right (+x)."""
        a, b, c, d = iso(x0, y1, z0), iso(x1, y1, z0), iso(x1, y1, z1), iso(x0, y1, z1)
        e, f, g = iso(x1, y0, z0), iso(x1, y0, z1), iso(x0, y0, z1)
        edge = dark(color, 0.4)
        left, right = left or color, right or dark(color)
        if self.f < 0:
            left, right = right, left
        self.shape(rounded([a, b, e, f, g, d], r), left,
                   [([a, b, c, d], top or light(color)), ([b, c, f, e], right), *paint,
                    ([d, c, b], edge, 2), ([c, f], edge, 2)], line)

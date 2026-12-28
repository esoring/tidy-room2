"""Buttons, messages and the camera that is swiped around."""
import math
from functools import lru_cache
from pathlib import Path

import pygame

from .art import INK, WHITE
from .settings import SCREEN_H, SCREEN_W

FONT = Path(__file__).parent / "fonts" / "Fredoka-SemiBold.ttf"
GOLD = (255, 200, 61)
CORAL = (255, 122, 107)
TAP = 14             # a press that moves less than this is a tap, not a swipe


@lru_cache(None)
def font(size):
    return pygame.font.Font(str(FONT), size)


@lru_cache(200)
def words(text, size, color=INK):
    return font(size).render(text, True, color)


def text(screen, message, center, size=32, color=INK):
    im = words(message, size, color)
    screen.blit(im, im.get_rect(center=center))


def clock(seconds):
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


def button(screen, rect, label, color=WHITE, size=32):
    pygame.draw.rect(screen, INK, rect.inflate(10, 10), border_radius=40)
    pygame.draw.rect(screen, color, rect, border_radius=36)
    text(screen, label, rect.center, size)


def toast(screen, message, y):
    im = words(message, 30, WHITE)
    r = im.get_rect(center=(SCREEN_W // 2, y))
    pygame.draw.rect(screen, INK, r.inflate(50, 26), border_radius=30)
    screen.blit(im, r)


class Camera:
    """Which part of a big picture is on the screen. bottom is covered by a panel."""

    def __init__(self, size, bottom=0):
        self.bottom = bottom
        self.speed = (0, 0)
        self.target = None
        self.x = self.y = 0
        self.resize(size)
        self.x, self.y = (size[0] - SCREEN_W) / 2, (size[1] - SCREEN_H + bottom) / 2
        self.move(0, 0)

    def resize(self, size):
        self.size = size
        self.move(0, 0)

    def move(self, dx, dy):
        w, h = self.size[0], self.size[1] + self.bottom
        self.x = (w - SCREEN_W) / 2 if w <= SCREEN_W else min(max(self.x + dx, 0), w - SCREEN_W)
        self.y = (h - SCREEN_H) / 2 if h <= SCREEN_H else min(max(self.y + dy, 0), h - SCREEN_H)

    def swipe(self, rel):
        self.target = None
        self.move(-rel[0], -rel[1])
        self.speed = tuple(.6 * s - .4 * 60 * r for s, r in zip(self.speed, rel))

    def show(self, x, y):
        """Glide until this point is in the middle."""
        self.speed = (0, 0)
        self.target = (x - SCREEN_W / 2, y - (SCREEN_H - self.bottom) / 2)

    def edge(self, pos, dt):
        """Scroll while something is carried near the edge of the screen."""
        self.target, self.speed = None, (0, 0)
        out = []
        for p, end in ((pos[0], SCREEN_W), (pos[1], SCREEN_H - self.bottom)):
            out.append(-max(0, 110 - p) if p < end / 2 else max(0, p - end + 110))
        self.move(*(max(-110, min(110, o)) * 7 * dt for o in out))

    def update(self, dt, swiping):
        if swiping:
            self.speed = tuple(s * math.exp(-8 * dt) for s in self.speed)      # a finger that stops stops the glide
        elif self.target:
            k = 1 - math.exp(-7 * dt)
            self.move((self.target[0] - self.x) * k, (self.target[1] - self.y) * k)
        else:
            self.move(self.speed[0] * dt, self.speed[1] * dt)
            self.speed = tuple(s * math.exp(-4 * dt) for s in self.speed)

    def world(self, pos):
        return pos[0] + self.x, pos[1] + self.y

    def view(self):
        return pygame.Rect(int(self.x), int(self.y), SCREEN_W, SCREEN_H)

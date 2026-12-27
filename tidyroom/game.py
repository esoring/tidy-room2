"""The game: pick things up, put them where they belong."""
import asyncio
import math
import random
import sys
from pathlib import Path

import pygame

from . import audio
from .art import INK, WHITE, iso, star
from .items import ITEMS, SLOTS, picture
from .room import paint_room
from .settings import CORNER, FPS, SCREEN_H, SCREEN_W, TITLE

FONT = Path(__file__).parent / "fonts" / "Fredoka-SemiBold.ttf"
SNAP = 75            # how near (in pixels) a thing must come to its place
HINT_AFTER = 3       # seconds of holding a thing before its place shows up anyway
GOLD = (255, 200, 61)
AGAIN = pygame.Rect(40, 700, 230, 64)


def screen_pos(at):
    x, y = iso(*at)
    return CORNER[0] + x, CORNER[1] + y


def _resting_places():
    """Where a dropped thing can lie without hiding: open floor, the bed and the desk."""
    def grid(x0, x1, y, z0, z1):
        return [(x0 + i * .1, y, z0 + k * .1) for i in range(round((x1 - x0) * 10) + 1)
                for k in range(round((z1 - z0) * 10) + 1)]
    spots = (grid(1.3, 3.7, 0, 2.3, 3.7) + grid(3.7, 3.7, 0, 1.2, 2.2)
             + grid(2.1, 3.1, .7, 1.1, 1.7) + grid(.3, .5, .8, 1.4, 1.9))
    return [screen_pos(s) for s in spots]


REST = _resting_places()


class Item:
    def __init__(self, name, kind, painter, start):
        self.name, self.kind = name, kind
        self.start = screen_pos(start)
        self.messy, self.neat = picture(painter, False), picture(painter, True)
        self.ghost = self.neat.copy()
        self.ghost.fill((255, 240, 160), special_flags=pygame.BLEND_RGB_MAX)
        self.reset()

    def reset(self):
        self.pos = self.goal = self.start
        self.slot = None
        self.pop = 0.0          # a short squash after landing, 1 -> 0

    def middle(self):
        return self.pos[0], self.pos[1] - 18

    def update(self, dt):
        k = 1 - math.exp(-16 * dt)
        self.pos = tuple(p + (g - p) * k for p, g in zip(self.pos, self.goal))
        self.pop = max(0, self.pop - dt * 2.5)

    def draw(self, screen, held=False):
        im = self.neat if self.slot else self.messy
        s = 1.12 if held else 1 + .22 * math.sin(self.pop * 14) * self.pop
        w, h = im.get_size()
        if s != 1:
            im = pygame.transform.smoothscale(im, (int(w * (2 - s if not held else s)), int(h * s)))
        x, y = self.pos
        screen.blit(im, (x - im.get_width() / 2, y - im.get_height() * 130 / 170))


class Game:
    def __init__(self):
        pygame.init()
        audio.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(str(FONT), 34)
        self.big = pygame.font.Font(str(FONT), 72)
        self.room, self.front = paint_room()
        self.items = [Item(*i) for i in ITEMS]
        self.slots = [(kind, screen_pos(at)) for kind, places in SLOTS.items() for at in places]
        self.running = True
        self.reset()

    def reset(self):
        for i in self.items:
            i.reset()
        self.loose = list(self.items)     # drawn in this order, last on top
        self.held = self.chosen = None
        self.grab = (0, 0)
        self.hold_time = 0.0
        self.time = 0.0
        self.done_for = 0.0               # seconds since everything became tidy
        self.sparks = []

    # ---- rules ----
    def place_for(self, item):
        """The nearest free place for this kind of thing, and how far it is."""
        taken = [i.slot for i in self.items]
        return min((math.dist(item.goal, at), at) for kind, at in self.slots if kind == item.kind and at not in taken)

    def tidy(self, item, at):
        item.slot = item.goal = at
        item.pop = 1.0
        self.loose.remove(item)
        if self.chosen is item:
            self.chosen = None
        count = len(self.items) - len(self.loose)
        audio.play(f"tidy{count - 1}")
        self.burst(at[0], at[1] - 25, 9)
        if not self.loose:
            audio.play("done")

    def pick(self, pos, touch=False):
        near = [(math.dist(pos, i.middle()), n) for n, i in enumerate(self.loose)]
        if not near or min(near)[0] > 52:
            return
        self.held = self.loose.pop(min(near)[1])
        self.loose.append(self.held)
        self.chosen = None
        lift = 45 if touch else 8         # keep it visible above a finger
        self.grab = (self.held.pos[0] - pos[0], self.held.pos[1] - pos[1] - lift)
        self.hold_time = 0.0
        self.move(pos)
        audio.play("pick")

    def move(self, pos):
        if self.held:
            self.held.goal = (min(max(pos[0] + self.grab[0], 40), SCREEN_W - 40),
                              min(max(pos[1] + self.grab[1], 60), SCREEN_H - 20))

    def drop(self):
        item, self.held = self.held, None
        if not item:
            return
        far, at = self.place_for(item)
        if far < SNAP:
            self.tidy(item, at)
            return
        others = [i.goal for i in self.loose if i is not item]
        item.goal = min(REST, key=lambda r: math.dist(r, item.goal) + 80 * any(math.dist(r, o) < 42 for o in others))
        item.pop = .6
        audio.play("drop")

    def handle(self, e):
        if e.type == pygame.QUIT:
            self.running = False
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if not self.loose:
                if self.done_for > 1 and AGAIN.collidepoint(e.pos):
                    self.reset()
            elif not self.held:
                self.pick(e.pos, getattr(e, "touch", False))
        elif e.type == pygame.MOUSEMOTION:
            self.move(e.pos)
        elif (e.type == pygame.MOUSEBUTTONUP and e.button == 1) or e.type == pygame.WINDOWFOCUSLOST:
            self.drop()
        elif e.type == pygame.KEYDOWN and not self.held:
            self.key(e.key)

    def key(self, key):
        """Playing without a mouse: arrows or Tab choose a thing, Space or Enter tidies it."""
        go = key in (pygame.K_SPACE, pygame.K_RETURN)
        if not self.loose:
            if go and self.done_for > 1:
                self.reset()
        elif key in (pygame.K_LEFT, pygame.K_UP, pygame.K_RIGHT, pygame.K_DOWN, pygame.K_TAB):
            order = [i for i in self.items if i in self.loose]
            step = -1 if key in (pygame.K_LEFT, pygame.K_UP) else 1
            n = order.index(self.chosen) + step if self.chosen else 0
            self.chosen = order[n % len(order)]
        elif go and self.chosen:
            self.tidy(self.chosen, self.place_for(self.chosen)[1])

    # ---- picture ----
    def burst(self, x, y, n):
        for _ in range(n):
            a, v = random.uniform(0, math.tau), random.uniform(60, 190)
            self.sparks.append([x, y, math.cos(a) * v, math.sin(a) * v - 60, random.uniform(.5, .9)])

    def update(self, dt):
        self.time += dt
        self.hold_time += dt
        for i in self.items:
            i.update(dt)
        if not self.loose:
            if int(self.done_for * 4) != int((self.done_for + dt) * 4) and self.done_for < 4:
                self.burst(random.randint(150, 1050), random.randint(80, 600), 7)
            self.done_for += dt
        for s in self.sparks:
            s[0] += s[2] * dt
            s[1] += s[3] * dt
            s[3] += 220 * dt
            s[4] -= dt
        self.sparks = [s for s in self.sparks if s[4] > 0]

    def pill(self, rect, color, text):
        pygame.draw.rect(self.screen, INK, rect.inflate(10, 10), border_radius=40)
        pygame.draw.rect(self.screen, color, rect, border_radius=36)
        im = self.font.render(text, True, INK)
        self.screen.blit(im, im.get_rect(center=rect.center))

    def draw(self):
        screen = self.screen
        screen.blit(self.room, (0, 0))
        if self.held:
            far, at = self.place_for(self.held)
            glow = max(1 - (far - SNAP) / 140, .55 if self.hold_time > HINT_AFTER else 0)
            if glow > 0:
                self.held.ghost.set_alpha(int(min(glow, 1) * (175 + 50 * math.sin(self.time * 6))))
        # what lies in the crate and the basket goes behind their fronts
        for i in sorted((i for i in self.items if i.slot), key=lambda i: i.slot[1]):
            i.draw(screen)
        if self.held and glow > 0:
            screen.blit(self.held.ghost, (at[0] - 75, at[1] - 130))
        screen.blit(self.front, (0, 0))
        for i in sorted(self.loose, key=lambda i: i.pos[1]):
            if i is not self.held:
                i.draw(screen)
        if self.chosen:
            x, y = self.chosen.middle()
            y -= 62 + 5 * math.sin(self.time * 6)
            pygame.draw.polygon(screen, INK, [(x - 21, y - 15), (x + 21, y - 15), (x, y + 18)])
            pygame.draw.polygon(screen, GOLD, [(x - 12, y - 10), (x + 12, y - 10), (x, y + 9)])
        if self.held:
            self.held.draw(screen, held=True)
        if not self.loose:
            t = min(self.done_for / 1.5, 1)
            screen.fill([int(255 + (c - 255) * t) for c in (255, 226, 165)], special_flags=pygame.BLEND_MULT)
        for x, y, _, _, left in self.sparks:
            pygame.draw.polygon(screen, INK, star(x, y, 15 * min(1, left * 2)))
            pygame.draw.polygon(screen, (255, 226, 110), star(x, y, 9 * min(1, left * 2)))
        if self.done_for > 1:
            # in the free corner, so the tidy room stays in view
            screen.blit(self.big.render("All tidy!", True, INK), (36, 30))
            self.pill(AGAIN, GOLD, "Play again")
        else:
            self.pill(pygame.Rect(40, 40, 150, 58), WHITE, f"{len(self.items) - len(self.loose)} / {len(self.items)}")

    async def run(self):
        """The loop is async so the browser gets control back every frame."""
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, .05)
            for e in pygame.event.get():
                self.handle(e)
            self.update(dt)
            self.draw()
            pygame.display.flip()
            await asyncio.sleep(0)
        if sys.platform != "emscripten":
            pygame.quit()

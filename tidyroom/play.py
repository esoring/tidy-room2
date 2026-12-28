"""Tidying a room: swipe to look around, pick things up, put them where they belong."""
import math
import random
from functools import lru_cache

import pygame

from . import audio
from .art import INK, WHITE, star
from .items import ANCHOR, body, picture
from .room import Room
from .settings import SCREEN_H, SCREEN_W
from .themed_items import THINGS
from .ui import GOLD, Camera, button, clock, text, toast

SNAP = 75            # how near (in pixels) a thing must come to its place
HINT_AFTER = 3       # seconds of holding a thing before its place shows up anyway
MENU = pygame.Rect(40, 40, 130, 58)
FIND = pygame.Rect(1000, 40, 160, 58)
AGAIN = pygame.Rect(40, 700, 230, 64)
NEXT = pygame.Rect(910, 700, 250, 64)


class Item:
    def __init__(self, name, x, y, on):
        self.name, self.kind = name, THINGS[name][0]
        self.pos = self.goal = (x, y)
        self.on = on            # the piece of furniture it lies on, or None for the floor
        self.slot = None        # (piece, number) once it is tidied
        self.pop = 0.0          # a short squash after landing, 1 -> 0
        self.baked = False      # part of the room's picture

    def middle(self):
        r = body(self.name)
        return self.pos[0] + r.centerx, self.pos[1] + r.centery

    def body(self):
        """The space it takes up where it lies."""
        return body(self.name).move(*self.goal)

    def update(self, dt):
        k = 1 - math.exp(-16 * dt)
        self.pos = tuple(p + (g - p) * k for p, g in zip(self.pos, self.goal))
        self.pop = max(0, self.pop - dt * 2.5)

    def draw(self, screen, cam, held=False):
        im = picture(self.name, bool(self.slot), self.slot[0].flip if self.slot else False)
        s = 1.12 if held else 1 + .22 * math.sin(self.pop * 14) * self.pop
        w, h = im.get_size()
        if s != 1:
            im = pygame.transform.smoothscale(im, (int(w * (s if held else 2 - s)), int(h * s)))
        x, y = self.pos
        screen.blit(im, (x - cam.x - im.get_width() / 2, y - cam.y - im.get_height() * ANCHOR[1] / h))


def ghost(name, flip, blocked):
    im = picture(name, True, flip).copy()
    if blocked:
        im.fill((255, 90, 90), special_flags=pygame.BLEND_RGB_MULT)
        im.fill((160, 20, 20), special_flags=pygame.BLEND_RGB_ADD)
    else:
        im.fill((255, 240, 160), special_flags=pygame.BLEND_RGB_MAX)
    return im


NIGHT = (34, 30, 60)         # the colors are multiplied with this where no lamp shines
LAMP = 250


@lru_cache(None)
def lamplight():
    light = pygame.Surface((LAMP * 2, LAMP * 2))
    light.fill(NIGHT)
    for i in range(40):
        t = 1 - (1 - i / 39) ** 1.5
        pygame.draw.circle(light, [n + (255 - n) * t for n in NIGHT], (LAMP, LAMP), LAMP - 110 * i / 39)
    return light


def nightfall(screen, x, y):
    """Darken everything but a round spot at (x, y)."""
    lamp = pygame.Rect(x - LAMP, y - LAMP, LAMP * 2, LAMP * 2)
    screen.blit(lamplight(), lamp, special_flags=pygame.BLEND_RGB_MULT)
    seen = lamp.clip(screen.get_rect())
    if not seen:
        seen = pygame.Rect(0, 0, 0, 0)
    for r in ((0, 0, SCREEN_W, seen.y), (0, seen.bottom, SCREEN_W, SCREEN_H - seen.bottom),
              (0, seen.y, seen.x, seen.h), (seen.right, seen.y, SCREEN_W - seen.right, seen.h)):
        screen.fill(NIGHT, r, pygame.BLEND_RGB_MULT)


class Play:
    def __init__(self, game, data, back):
        """back is called to leave the room."""
        self.game, self.data, self.back = game, data, back
        self.room = Room({**data, "things": []})
        self.slots = self.room.slots()
        self.cam = Camera(self.room.size)
        self.light = (SCREEN_W / 2, SCREEN_H / 2)        # where the lamp of the night mode shines
        self.start(game.half.get(data["name"]))

    def start(self, half=None):
        """Scatter the things, or go on with a room that was left half tidied."""
        room = self.room
        self.items, self.seconds = [], 0.0
        if not (half and self.resume(half)):
            self.items, self.seconds = [], 0.0
            things = room.scatter(self.data["scatter"]) if "scatter" in self.data else self.data["things"]
            for name, *at in things:
                spot = room.settle(name, *room.px(*at), [i.body() for i in self.items])
                if spot:
                    self.items.append(Item(name, *spot[:2], spot[3]))
        self.loose = [i for i in self.items if not i.slot]
        self.held = self.chosen = None
        self.swiping = False
        self.grab = self.pointer = (0, 0)
        self.hold_time = self.time = 0.0
        self.done_for = 0.0               # seconds since everything became tidy
        self.sparks = []
        self.next = None                  # what follows once everything is tidy: (label, action, message)
        self.record = False
        self.image = pygame.Surface(room.size)
        room.paint(self.image, [(*i.slot, i.name) for i in self.items if i.slot])

    def keep(self):
        """Remember how far this room is: [name, number of its place] or [name, x, y, z] for every thing."""
        if not self.loose or self.data.get("surprise"):
            return
        places = [(p, n) for _, p, n, _ in self.slots]
        spots = {s[:2]: s[2] for s in self.room.spots()}
        things = [[i.name, places.index(i.slot)] if i.slot else [i.name, *spots.get(tuple(i.goal), (1, 0, 1))] for i in self.items]
        half = self.game.half
        half.pop(self.data["name"], None)
        half[self.data["name"]] = {"seconds": round(self.seconds, 1), "things": things}
        while len(half) > 8:                             # the ones left longest ago are forgotten
            del half[next(iter(half))]
        self.game.save_rooms()

    def resume(self, half):
        """Put the things back as keep() found them; False if that does not fit this room."""
        try:
            names = self.data["scatter"] if "scatter" in self.data else [t[0] for t in self.data["things"]]
            if sorted(t[0] for t in half["things"]) != sorted(names):
                return False
            used = set()
            for name, *at in sorted(half["things"], key=len):            # those in their places first
                if len(at) == 1:
                    kind, piece, n, pos = self.slots[at[0]]
                    if kind != THINGS[name][0] or at[0] in used:
                        return False
                    used.add(at[0])
                    item = Item(name, *pos, None)
                    item.slot, item.baked = (piece, n), True
                    self.items.append(item)
                    continue
                self.loose = [i for i in self.items if not i.slot]
                spot = self.room.settle(name, *self.room.px(*at), [i.body() for i in self.loose])
                if not spot:
                    return False
                self.items.append(Item(name, *spot[:2], spot[3]))
            self.seconds = float(half["seconds"])
            return any(not i.slot for i in self.items)
        except (KeyError, TypeError, ValueError, IndexError):
            return False

    # ---- rules ----
    def place_for(self, item):
        """The nearest free place for this kind of thing: (distance, blocked, piece, number, position).

        A place is blocked while an untidied thing lies on it."""
        taken = [i.slot for i in self.items if i.slot]
        best = None
        for kind, piece, n, at in self.slots:
            if kind == item.kind and (piece, n) not in taken:
                far = math.dist(item.goal, at)
                if best is None or far < best[0]:
                    best = (far, self.blocked(item, piece, at), piece, n, at)
        return best

    def blocked(self, item, piece, at):
        space = picture(item.name, True, piece.flip).get_bounding_rect(min_alpha=128).move(at[0] - ANCHOR[0], at[1] - ANCHOR[1])
        return any(i is not item and i.on is piece and i.body().colliderect(space) for i in self.loose)

    def tidy(self, item, piece, n, at):
        item.slot, item.goal, item.pop = (piece, n), at, 1.0
        self.loose.remove(item)
        self.chosen = None
        count = len(self.items) - len(self.loose)
        audio.play(f"tidy{(count - 1) % 12}")
        self.burst(at[0], at[1] - 25, 9)
        if not self.loose:
            audio.play("done")
            self.record = self.game.finished(self.data, self.seconds)
            self.next = self.game.after(self.data)
        else:
            self.keep()

    def pick(self, pos, touch=False):
        x, y = self.cam.world(pos)
        near = []
        for i in self.loose:
            r = body(i.name).move(*i.pos).inflate(24, 24)
            if r.collidepoint(x, y):
                near.append((math.dist((x, y), i.middle()), self.loose.index(i)))
        if not near:
            return False
        self.held = self.loose.pop(min(near)[1])
        self.loose.append(self.held)
        self.chosen = None
        self.before = self.held.goal
        lift = 45 if touch else 8         # keep it visible above a finger
        self.grab = (self.held.pos[0] - x, self.held.pos[1] - y - lift)
        self.hold_time = 0.0
        self.carry(pos)
        audio.play("pick")
        return True

    def carry(self, pos):
        self.pointer = pos
        x, y = self.cam.world(pos)
        self.held.goal = x + self.grab[0], y + self.grab[1]

    def drop(self):
        item, self.held = self.held, None
        self.swiping = False
        if not item:
            return
        far, blocked, *place = self.place_for(item)
        if far < SNAP and not blocked:
            self.tidy(item, *place)
            return
        # never on top of another thing: the nearest free spot, else back to where it was
        spot = self.room.settle(item.name, *item.goal, self.taken(item))
        if spot:
            item.goal, item.on = spot[:2], spot[3]
        else:
            item.goal = self.before
        item.pop = .6
        audio.play("drop")

    def taken(self, item):
        neat = [picture(i.name, True, i.slot[0].flip).get_bounding_rect(min_alpha=128).move(
            i.goal[0] - ANCHOR[0], i.goal[1] - ANCHOR[1]) for i in self.items if i.slot]
        return neat + [i.body() for i in self.loose if i is not item]

    # ---- input ----
    def handle(self, e):
        if e.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
            self.light = e.pos
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if MENU.collidepoint(e.pos):
                self.leave()
            elif not self.loose and self.done_for > 1 and AGAIN.collidepoint(e.pos):
                self.start()
            elif self.next and self.done_for > 1 and NEXT.collidepoint(e.pos):
                self.next[1]()
            elif self.loose and FIND.collidepoint(e.pos):
                self.choose(1)
            elif not self.held and not self.pick(e.pos, getattr(e, "touch", False)):
                self.swiping = True
                self.cam.target = None
                self.cam.speed = (0, 0)
        elif e.type == pygame.MOUSEMOTION:
            if self.held:
                self.carry(e.pos)
            elif self.swiping:
                self.cam.swipe(e.rel)
        elif (e.type == pygame.MOUSEBUTTONUP and e.button == 1) or e.type == pygame.WINDOWFOCUSLOST:
            self.drop()
        elif e.type == pygame.MOUSEWHEEL and not self.held:
            self.cam.move(e.x * 60, -e.y * 60)
        elif e.type == pygame.KEYDOWN and not self.held:
            self.key(e.key)

    def leave(self):
        if len(self.loose) < len(self.items):
            self.keep()
        self.back()

    def key(self, key):
        """Without a mouse: arrows or Tab choose a thing, Space or Enter tidies it, Escape leaves."""
        go = key in (pygame.K_SPACE, pygame.K_RETURN)
        if key == pygame.K_ESCAPE:
            self.leave()
        elif not self.loose:
            if go and self.done_for > 1:
                self.next[1]() if self.next else self.start()
        elif key in (pygame.K_LEFT, pygame.K_UP):
            self.choose(-1)
        elif key in (pygame.K_RIGHT, pygame.K_DOWN, pygame.K_TAB):
            self.choose(1)
        elif go and self.chosen:
            _, blocked, *place = self.place_for(self.chosen)
            if blocked:
                audio.play("drop")
                if self.chosen.on:           # it may be in the way itself: put it on the floor
                    spot = self.room.settle(self.chosen.name, *self.chosen.goal, self.taken(self.chosen), floor=True)
                    if spot:
                        self.chosen.goal, self.chosen.on = spot[:2], None
            else:
                self.cam.show(*place[2])
                self.tidy(self.chosen, *place)

    def choose(self, step):
        order = [i for i in self.items if not i.slot]
        n = order.index(self.chosen) + step if self.chosen else 0
        self.chosen = order[n % len(order)]
        self.cam.show(*self.chosen.goal)

    # ---- picture ----
    def burst(self, x, y, n):
        for _ in range(n):
            a, v = random.uniform(0, math.tau), random.uniform(60, 190)
            self.sparks.append([x, y, math.cos(a) * v, math.sin(a) * v - 60, random.uniform(.5, .9)])

    def update(self, dt):
        self.time += dt
        self.hold_time += dt
        if self.loose or self.held:
            self.seconds += dt
        if self.held:
            self.cam.edge(self.pointer, dt)
            self.carry(self.pointer)
        else:
            self.cam.update(dt, self.swiping)
        for i in self.items:
            if not i.baked:
                i.update(dt)
                if i.slot and not i.pop:
                    i.baked = True
                    self.room.paint(self.image, [(*j.slot, j.name) for j in self.items if j.baked],
                                    self.room.rect(i.slot[0]).inflate(160, 200))
        if not self.loose:
            if int(self.done_for * 4) != int((self.done_for + dt) * 4) and self.done_for < 4:
                self.burst(self.cam.x + random.randint(150, 1050), self.cam.y + random.randint(80, 600), 7)
            self.done_for += dt
        for s in self.sparks:
            s[0] += s[2] * dt
            s[1] += s[3] * dt
            s[3] += 220 * dt
            s[4] -= dt
        self.sparks = [s for s in self.sparks if s[4] > 0]

    def draw(self, screen):
        cam = self.cam
        view = cam.view()
        if not pygame.Rect((0, 0), self.room.size).contains(view):
            screen.fill(self.room.sky)
        screen.blit(self.image, (-view.x, -view.y))
        for i in self.items:
            if i.slot and not i.baked:
                i.draw(screen, cam)
        for i in sorted(self.loose, key=lambda i: i.pos[1]):
            if i is not self.held and view.inflate(200, 200).collidepoint(i.pos):
                i.draw(screen, cam)
        if self.game.mode == "Night" and self.loose:
            x, y = self.light
            if self.chosen:
                x, y = self.chosen.middle()
                x, y = x - cam.x, y - cam.y
            nightfall(screen, x, y)
        if self.held:
            self.draw_place(screen)
            self.held.draw(screen, cam, held=True)
        if self.chosen:
            x, y = self.chosen.middle()
            x, y = x - cam.x, y - cam.y - 62 - 5 * math.sin(self.time * 6)
            pygame.draw.polygon(screen, INK, [(x - 21, y - 15), (x + 21, y - 15), (x, y + 18)])
            pygame.draw.polygon(screen, GOLD, [(x - 12, y - 10), (x + 12, y - 10), (x, y + 9)])
        if not self.loose:
            t = min(self.done_for / 1.5, 1)
            screen.fill([int(255 + (c - 255) * t) for c in (255, 226, 165)], special_flags=pygame.BLEND_MULT)
        for x, y, _, _, left in self.sparks:
            x, y = x - cam.x, y - cam.y
            pygame.draw.polygon(screen, INK, star(x, y, 15 * min(1, left * 2)))
            pygame.draw.polygon(screen, (255, 226, 110), star(x, y, 9 * min(1, left * 2)))
        button(screen, MENU, "Back", size=30)
        if self.done_for > 1:
            card = pygame.Rect(430, 28, 340, 96)
            pygame.draw.rect(screen, INK, card.inflate(10, 10), border_radius=52)
            pygame.draw.rect(screen, WHITE, card, border_radius=48)
            text(screen, "All tidy!", card.center, 62)
            button(screen, AGAIN, "Play again", WHITE if self.next else GOLD)
            if self.next:
                button(screen, NEXT, self.next[0], GOLD)
                if self.next[2]:
                    toast(screen, self.next[2], 180)
            if self.game.mode == "Stopwatch":
                toast(screen, clock(self.seconds) + ("   Your best time!" if self.record else ""), 645)
        else:
            button(screen, pygame.Rect(525, 40, 150, 58), f"{len(self.items) - len(self.loose)} / {len(self.items)}")
            button(screen, FIND, "Find one", size=30)
            if self.game.mode == "Stopwatch":
                toast(screen, clock(self.seconds), 142)

    def draw_place(self, screen):
        far, blocked, piece, _, at = self.place_for(self.held)
        glow = max(1 - (far - SNAP) / 140, .6 if self.hold_time > HINT_AFTER else 0)
        if glow <= 0:
            return
        if blocked and far < SNAP:
            toast(screen, "Something untidy is in the way here", 205)
        x, y = at[0] - self.cam.x, at[1] - self.cam.y
        im = ghost(self.held.name, piece.flip, blocked)
        im.set_alpha(int(min(glow, 1) * (175 + 50 * math.sin(self.time * 6))))
        screen.blit(im, (x - ANCHOR[0], y - ANCHOR[1]))
        if not (0 < x < SCREEN_W and 0 < y < SCREEN_H):     # its place is out of view: point there
            cx, cy = min(max(x, 60), SCREEN_W - 60), min(max(y, 160), SCREEN_H - 60)
            a = math.atan2(y - cy, x - cx)
            for r, c in ((40, INK), (28, GOLD)):
                pygame.draw.polygon(screen, c, [(cx + r * math.cos(a + t), cy + r * math.sin(a + t)) for t in (0, 2.3, -2.3)])

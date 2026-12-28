"""The start screen: the worlds, the levels of one world, and the player's own rooms."""
import pygame

from . import audio
from .art import INK, WHITE, light, star
from .room import WALLS, Room
from .rooms import BUILD_AFTER, ROOMS, WORLDS, furnish
from .settings import BACK, SCREEN_H, SCREEN_W
from .ui import CORAL, GOLD, TAP, button, clock, font, text, toast

CARD_W, CARD_H, GAP = 350, 270, 36
LEFT = pygame.Rect(40, 44, 200, 58)
SECOND = pygame.Rect(256, 44, 170, 58)
RIGHT = pygame.Rect(960, 44, 200, 58)
MODES = {"Relax": "No clock, no hurry", "Stopwatch": "Beat your own best time", "Night": "Only your lamp shines: move it around"}

thumbs = {}          # small pictures, kept while the game runs


def look(room):
    """Changes whenever the room's picture does."""
    return str([room[k] for k in ("w", "d", "walls", "floor", "furniture")])


class Menu:
    def __init__(self, game, view=None):
        """view: None for all worlds, the number of a world, or "mine"."""
        self.game, self.view = game, view
        self.press = None            # where the finger went down, and the scroll at that time
        self.sure = None             # the room whose Delete button was tapped once
        self.message, self.message_for = "", 0.0
        # start at the first level that is still to do
        self.todo = next((r for r in ROOMS if r["name"] not in game.done), ROOMS[0])
        cards = self.items()
        here = next((n for n, (what, x) in enumerate(cards) if x is self.todo or (what == "world" and self.todo in x["levels"])), 0)
        self.scroll = 0
        self.move((here // 2 - 1) * (CARD_W + GAP))

    def items(self):
        """What the cards show: ("world", world), ("level", level), ("own", room) or ("new", None)."""
        if self.view is None:
            return [("world", w) for w in WORLDS]
        if self.view == "mine":
            return [("own", r) for r in self.game.rooms] + [("new", None)]
        return [("level", r) for r in WORLDS[self.view]["levels"]]

    def cards(self):
        """(rectangle, what, which)"""
        return [(pygame.Rect(40 + (n // 2) * (CARD_W + GAP) - self.scroll, 150 + (n % 2) * (CARD_H + GAP + 14), CARD_W, CARD_H), *item)
                for n, item in enumerate(self.items())]

    def move(self, to):
        right = self.cards()[-1][0].right + self.scroll + 40
        self.scroll = min(max(to, 0), max(0, right - SCREEN_W))

    @staticmethod
    def buttons(card):
        return pygame.Rect(card.x + 16, card.bottom - 62, 110, 46), pygame.Rect(card.right - 136, card.bottom - 62, 120, 46)

    def say(self, message):
        self.message, self.message_for = message, 3.0

    # ---- input ----
    def handle(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            self.press = (e.pos, self.scroll, False)
        elif e.type == pygame.MOUSEMOTION and self.press:
            start, scroll, moved = self.press
            if moved or abs(e.pos[0] - start[0]) > TAP:
                self.press = (start, scroll, True)
                self.move(scroll + start[0] - e.pos[0])
        elif e.type == pygame.MOUSEWHEEL:
            self.move(self.scroll + (e.x - e.y) * 80)
        elif e.type == pygame.KEYDOWN:
            self.key(e.key)
        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1 and self.press:
            moved, self.press = self.press[2], None
            if not moved:
                self.tap(e.pos)

    def key(self, key):
        """Arrows scroll, Enter plays the next level, digits play a level of this world, M changes the mode, Escape goes back."""
        if key in (pygame.K_LEFT, pygame.K_RIGHT):
            self.move(self.scroll + (CARD_W + GAP) * (1 if key == pygame.K_RIGHT else -1))
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            self.game.play(self.todo, self.game.menu)
        elif key == pygame.K_m:
            self.change_mode()
        elif key == pygame.K_ESCAPE and self.view is not None:
            self.game.worlds()
        elif pygame.K_0 <= key <= pygame.K_9 and isinstance(self.view, int):
            n = (key - pygame.K_1) % 10              # the 0 key is level 10
            if n < len(self.items()) and not self.locked("level", self.items()[n][1]):
                self.game.play(self.items()[n][1], self.game.menu)

    def change_mode(self):
        names = list(MODES)
        self.game.mode = names[(names.index(self.game.mode) + 1) % len(names)]
        self.game.save_rooms()
        audio.play("pick")
        self.say(f"{self.game.mode}: {MODES[self.game.mode]}")

    def tap(self, pos):
        sure, self.sure = self.sure, None
        if self.view is None:
            if LEFT.collidepoint(pos):
                self.change_mode()
                return
            if SECOND.collidepoint(pos):
                self.game.surprise()
                return
            if RIGHT.collidepoint(pos):
                if self.game.can_build() or self.game.rooms:
                    self.game.scene = Menu(self.game, "mine")
                else:
                    audio.play("drop")
                    self.say(f"Finish {BUILD_AFTER} levels to build your own rooms")
                return
        elif LEFT.collidepoint(pos):
            self.game.worlds()
            return
        elif RIGHT.collidepoint(pos):
            self.change_mode()
            return
        for card, what, x in self.cards():
            if not card.collidepoint(pos):
                continue
            edit, delete = self.buttons(card)
            if self.locked(what, x):
                audio.play("drop")
                self.say(f"Finish {BUILD_AFTER} levels to build your own rooms" if what == "new" else "Finish the levels before this one first")
            elif what == "world":
                self.game.scene = Menu(self.game, WORLDS.index(x))
            elif what == "new":
                self.game.edit(self.game.new_room())
            elif what == "own" and delete.collidepoint(pos):
                if sure is x:
                    self.game.delete_room(x)
                    self.move(self.scroll)
                else:
                    self.sure = x
            elif what == "own" and (edit.collidepoint(pos) or Room(x).problem()):
                self.game.edit(x)
            else:
                self.game.play(x, self.game.menu)
            return

    def locked(self, what, x):
        if what == "world":
            return not any(self.game.is_open(r) for r in x["levels"])
        if what == "new":
            return not self.game.can_build()
        return what == "level" and not self.game.is_open(x)

    # ---- picture ----
    @staticmethod
    def shown(what, x):
        """The room on a card's picture."""
        return x["levels"][0] if what == "world" else x or ROOMS[0]

    def update(self, dt):
        self.message_for = max(0, self.message_for - dt)
        # one small picture per frame, so the menu shows up at once
        for card, what, x in self.cards():
            if what != "new" and card.right > 0 and card.x < SCREEN_W and not self.locked(what, x):
                room = furnish(self.shown(what, x))
                if look(room) not in thumbs:
                    thumbs[look(room)] = Room(room).thumb(CARD_W - 20, CARD_H - 76)
                    return

    def draw(self, screen):
        game = self.game
        screen.fill(BACK)
        for x, y, r in ((130, 640, 210), (1090, 690, 240), (1080, 120, 130)):
            pygame.draw.circle(screen, light(BACK, .25), (x, y), r)
        for card, what, x in self.cards():
            if card.right < 0 or card.x > SCREEN_W:
                continue
            pygame.draw.rect(screen, INK, card.inflate(12, 12), border_radius=36)
            pygame.draw.rect(screen, WHITE, card, border_radius=30)
            if self.locked(what, x):
                self.draw_locked(screen, card, what, x)
            elif what == "new":
                pygame.draw.circle(screen, GOLD, (card.centerx, card.centery - 26), 52)
                pygame.draw.rect(screen, INK, (card.centerx - 28, card.centery - 31, 56, 10), border_radius=5)
                pygame.draw.rect(screen, INK, (card.centerx - 5, card.centery - 54, 10, 56), border_radius=5)
                text(screen, "Build a room", (card.centerx, card.bottom - 52), 32)
            else:
                self.draw_card(screen, card, what, x)
        done = f"{sum(r['name'] in game.done for r in ROOMS)} of {len(ROOMS)} levels done"
        if self.view is None:
            text(screen, "Tidy Room", (SCREEN_W // 2 + 90, 72), 70)
            button(screen, LEFT, "Mode: " + game.mode, light(GOLD, .5), 22)
            button(screen, SECOND, "Surprise", CORAL, 28)
            button(screen, RIGHT, "My rooms", GOLD if game.can_build() else light(BACK, .4), 28)
            if not game.can_build():
                done += f": finish {BUILD_AFTER} to build your own rooms"
            text(screen, "Swipe for more worlds   -   " + done, (SCREEN_W // 2, SCREEN_H - 34), 26)
        else:
            title = "My rooms" if self.view == "mine" else WORLDS[self.view]["name"]
            text(screen, title, (SCREEN_W // 2, 72), 60)
            button(screen, LEFT, "Worlds", WHITE, 28)
            button(screen, RIGHT, "Mode: " + game.mode, light(GOLD, .5), 22)
            text(screen, done, (SCREEN_W // 2, SCREEN_H - 34), 26)
        if self.message_for:
            toast(screen, self.message, SCREEN_H - 40)

    @staticmethod
    def draw_locked(screen, card, what, x):
        pygame.draw.rect(screen, light(WALLS[Menu.shown(what, x)["walls"]][0], .4), card, border_radius=30)
        a, b = card.centerx, card.centery - 30
        pygame.draw.circle(screen, INK, (a, b - 18), 30, 10)
        pygame.draw.rect(screen, INK, (a - 42, b - 16, 84, 68), border_radius=14)
        pygame.draw.rect(screen, GOLD, (a - 34, b - 8, 68, 52), border_radius=8)
        pygame.draw.circle(screen, INK, (a, b + 16), 9)
        text(screen, "Build a room" if what == "new" else x["name"] if what == "world" else f"Level {ROOMS.index(x) + 1}", (a, card.bottom - 44), 32)

    def draw_card(self, screen, card, what, x):
        game, room = self.game, self.shown(what, x)
        own = what == "own"
        if "furniture" in room and look(room) in thumbs:
            screen.blit(thumbs[look(room)], (card.x + 10, card.y + (50 if own else 12)))
        if what == "world":
            count = sum(r["name"] in game.done for r in x["levels"])
            text(screen, x["name"], (card.centerx, card.bottom - 44), 32 if font(32).size(x["name"])[0] < CARD_W - 20 else 26)
            text(screen, f"{count} of {len(x['levels'])}", (card.centerx, card.bottom - 16), 22)
            starred = count == len(x["levels"])
        else:
            starred = x["name"] in game.done
            if own:
                edit, delete = self.buttons(card)
                button(screen, edit, "Edit", GOLD, 26)
                button(screen, delete, "Sure?" if self.sure is x else "Delete", CORAL if self.sure is x else WHITE, 26)
                text(screen, x["name"], (card.centerx, card.y + 26), 28)
            else:
                name = f"{ROOMS.index(x) + 1}. {x['name']}"
                text(screen, name, (card.centerx, card.bottom - 34), 32 if font(32).size(name)[0] < CARD_W - 20 else 25)
            notes = ["started"] if x["name"] in game.half else []
            if x["name"] in game.best:
                notes.append("best " + clock(game.best[x["name"]]))
            if notes:
                note = pygame.Rect(card.x + 14, card.y + (54 if own else 16), 26 + font(22).size("   ".join(notes))[0], 32)
                pygame.draw.rect(screen, WHITE, note, border_radius=16)
                text(screen, "   ".join(notes), note.center, 22)
        if starred:
            pygame.draw.polygon(screen, INK, star(card.right - 34, card.y + 36, 32))
            pygame.draw.polygon(screen, GOLD, star(card.right - 34, card.y + 36, 21))

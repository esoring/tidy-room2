"""The start screen: the levels, and the player's own rooms once all levels are done."""
import pygame

from . import audio
from .art import INK, WHITE, light, star
from .room import Room
from .rooms import ROOMS
from .settings import BACK, SCREEN_H, SCREEN_W
from .ui import CORAL, GOLD, TAP, button, text

CARD_W, CARD_H, GAP = 350, 270, 36


thumbs = {}          # small pictures, kept while the game runs


def look(room):
    """Changes whenever the room's picture does."""
    return str([room[k] for k in ("w", "d", "walls", "floor", "furniture")])


class Menu:
    def __init__(self, game):
        self.game = game
        self.press = None            # where the finger went down, and the scroll at that time
        self.sure = None             # the room whose Delete button was tapped once
        self.scroll = 0
        # start at the first level that is still to do
        todo = next((n for n, r in enumerate(ROOMS) if r["name"] not in game.done), 0)
        self.move((todo // 2 - 1) * (CARD_W + GAP))

    def cards(self):
        """(rectangle, room data or None for a new room, is it the player's own?)"""
        rooms = [(r, False) for r in ROOMS] + [(r, True) for r in self.game.rooms] + [(None, True)]
        return [(pygame.Rect(40 + (n // 2) * (CARD_W + GAP) - self.scroll, 150 + (n % 2) * (CARD_H + GAP + 14), CARD_W, CARD_H),
                 room, own) for n, (room, own) in enumerate(rooms)]

    def move(self, to):
        right = self.cards()[-1][0].right + self.scroll + 40
        self.scroll = min(max(to, 0), max(0, right - SCREEN_W))

    @staticmethod
    def buttons(card):
        return pygame.Rect(card.x + 16, card.bottom - 62, 110, 46), pygame.Rect(card.right - 136, card.bottom - 62, 120, 46)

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
        elif e.type == pygame.KEYDOWN and pygame.K_0 <= e.key <= pygame.K_9:
            n = (e.key - pygame.K_1) % 10            # the 0 key is level 10
            if self.game.is_open(n):
                self.game.play(ROOMS[n], self.game.menu)
        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1 and self.press:
            moved, self.press = self.press[2], None
            if not moved:
                self.tap(e.pos)

    def tap(self, pos):
        sure, self.sure = self.sure, None
        for card, room, own in self.cards():
            if not card.collidepoint(pos):
                continue
            edit, delete = self.buttons(card)
            if self.locked(room):
                audio.play("drop")
            elif room is None:
                self.game.edit(self.game.new_room())
            elif own and delete.collidepoint(pos):
                if sure is room:
                    self.game.delete_room(room)
                    self.move(self.scroll)
                else:
                    self.sure = room
            elif own and (edit.collidepoint(pos) or Room(room).problem()):
                self.game.edit(room)
            else:
                self.game.play(room, self.game.menu)
            return

    def locked(self, room):
        if room is None:
            return not self.game.can_build()
        return room in ROOMS and not self.game.is_open(ROOMS.index(room))

    def update(self, dt):
        # one small picture per frame, so the menu shows up at once
        for card, room, own in self.cards():
            if room and not self.locked(room) and look(room) not in thumbs and card.right > 0 and card.x < SCREEN_W:
                thumbs[look(room)] = Room(room).thumb(CARD_W - 20, CARD_H - 76)
                return

    def draw(self, screen):
        screen.fill(BACK)
        for x, y, r in ((130, 640, 210), (1090, 690, 240), (1080, 120, 130)):
            pygame.draw.circle(screen, light(BACK, .25), (x, y), r)
        text(screen, "Tidy Room", (SCREEN_W // 2, 72), 78)
        for card, room, own in self.cards():
            if card.right < 0 or card.x > SCREEN_W:
                continue
            pygame.draw.rect(screen, INK, card.inflate(12, 12), border_radius=36)
            pygame.draw.rect(screen, WHITE, card, border_radius=30)
            if self.locked(room):
                pygame.draw.rect(screen, light(BACK, .4), card, border_radius=30)
                x, y = card.centerx, card.centery - 36
                pygame.draw.circle(screen, INK, (x, y - 18), 30, 10)
                pygame.draw.rect(screen, INK, (x - 42, y - 16, 84, 68), border_radius=14)
                pygame.draw.rect(screen, GOLD, (x - 34, y - 8, 68, 52), border_radius=8)
                pygame.draw.circle(screen, INK, (x, y + 16), 9)
                text(screen, f"Level {ROOMS.index(room) + 1}" if room else "Build a room", (x, card.bottom - 62), 32)
                if room is None:
                    text(screen, f"Finish all {len(ROOMS)} levels first", (x, card.bottom - 28), 24)
                continue
            if room is None:
                pygame.draw.circle(screen, GOLD, (card.centerx, card.centery - 26), 52)
                pygame.draw.rect(screen, INK, (card.centerx - 28, card.centery - 31, 56, 10), border_radius=5)
                pygame.draw.rect(screen, INK, (card.centerx - 5, card.centery - 54, 10, 56), border_radius=5)
                text(screen, "Build a room", (card.centerx, card.bottom - 52), 32)
                continue
            if look(room) in thumbs:
                screen.blit(thumbs[look(room)], (card.x + 10, card.y + (50 if own else 12)))
            if own:
                edit, delete = self.buttons(card)
                button(screen, edit, "Edit", GOLD, 26)
                button(screen, delete, "Sure?" if self.sure is room else "Delete", CORAL if self.sure is room else WHITE, 26)
                text(screen, room["name"], (card.centerx, card.y + 26), 28)
            else:
                text(screen, f"{ROOMS.index(room) + 1}. {room['name']}", (card.centerx, card.bottom - 34), 32)
            if room["name"] in self.game.done:
                pygame.draw.polygon(screen, INK, star(card.right - 34, card.y + 36, 32))
                pygame.draw.polygon(screen, GOLD, star(card.right - 34, card.y + 36, 21))
        goal = "Swipe for more"
        if not self.game.can_build():
            goal += f"   -   {self.game.levels_done()} of {len(ROOMS)} levels done: finish all to build your own rooms"
        text(screen, goal, (SCREEN_W // 2, SCREEN_H - 34), 26)

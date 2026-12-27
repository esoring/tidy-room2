"""The start screen: choose a room or build your own."""
import pygame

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
        elif e.type == pygame.KEYDOWN and e.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
            self.game.play(ROOMS[e.key - pygame.K_1], self.game.menu)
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
            if room is None:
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

    def update(self, dt):
        # one small picture per frame, so the menu shows up at once
        for card, room, own in self.cards():
            if room and look(room) not in thumbs and card.right > 0 and card.x < SCREEN_W:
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
                text(screen, room["name"], (card.centerx, card.bottom - 34), 32)
            if room["name"] in self.game.done:
                pygame.draw.polygon(screen, INK, star(card.right - 34, card.y + 36, 32))
                pygame.draw.polygon(screen, GOLD, star(card.right - 34, card.y + 36, 21))
        right = self.cards()[-1][0].right + 40
        if right > SCREEN_W + 5:
            text(screen, "Swipe for more", (SCREEN_W // 2, SCREEN_H - 34), 26)

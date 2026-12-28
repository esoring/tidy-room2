"""The room builder: furniture and things are dragged from the panel into the room."""
import pygame

from . import audio
from .art import INK, WHITE, light
from .furniture import pictures
from .items import ANCHOR, body, picture
from .play import MENU
from .room import FLOORS, MAX_SIZE, MIN_SIZE, STEP, WALLS, Piece, Room
from .rooms import WORLDS
from .settings import SCREEN_H, SCREEN_W
from .themed_furniture import FURNITURE
from .themed_items import THINGS
from .ui import CORAL, GOLD, TAP, Camera, button, text, toast

PANEL = pygame.Rect(0, 630, SCREEN_W, 170)
TABS = {name: pygame.Rect(40 + i * 200, 560, 180, 52) for i, name in enumerate(("Furniture", "Things", "Room"))}
PLAY = pygame.Rect(1020, 40, 140, 58)
TURN = pygame.Rect(420, 40, 150, 58)
REMOVE = pygame.Rect(600, 40, 180, 58)
CELL = 170
THEME = pygame.Rect(720, 560, 360, 52)            # the world whose furniture and things are shown
BEFORE, AFTER = pygame.Rect(650, 560, 56, 52), pygame.Rect(1094, 560, 66, 52)
SETTINGS = ["Width -", "Width +", "Depth -", "Depth +", "Walls", "Floor", "Mess up"]


class Editor:
    def __init__(self, game, data, back):
        self.game, self.data, self.back = game, data, back
        self.room = Room(data)
        self.cam = Camera(self.room.size, bottom=SCREEN_H - TABS["Room"].y)
        self.tab, self.scroll = "Furniture", {"Furniture": 0, "Things": 0}
        self.theme = next((n for n, w in enumerate(WORLDS) if w["walls"] == data["walls"]), 0)
        self.sel = None          # ("furniture" or "things", number in the data)
        self.drag = None         # what is being moved, see press()
        self.message, self.message_for = "", 0.0
        self.icons = {}
        self.repaint()

    # ---- data ----
    def repaint(self):
        self.image = pygame.Surface(self.room.size)
        self.room.paint(self.image)

    def changed(self):
        """Things move out of the way of the furniture, then everything is saved."""
        self.room.refresh()
        self.cam.resize(self.room.size)
        taken, kept = [], []
        for t in self.data["things"]:
            spot = self.room.settle(t[0], *self.room.px(*t[1:]), taken)
            if spot:
                taken.append(body(t[0]).move(spot[0], spot[1]))
                kept.append([t[0], *spot[2]])
        if len(kept) < len(self.data["things"]):
            self.say("Some things did not fit any more")
        self.data["things"] = kept
        self.repaint()
        self.game.save_rooms()

    def say(self, message):
        self.message, self.message_for = message, 3.5

    def names(self):
        """What the panel offers: the furniture of the chosen world, or the things that belong in it."""
        pieces = WORLDS[self.theme]["pieces"]
        if self.tab == "Furniture":
            return pieces
        kinds = {kind for p in pieces for kind in FURNITURE[p].slots}
        return [n for n, (kind, _) in THINGS.items() if kind in kinds]

    def change_theme(self, step):
        self.theme = (self.theme + step) % len(WORLDS)
        self.scroll = {"Furniture": 0, "Things": 0}
        if self.tab == "Room":
            self.data["walls"], self.data["floor"] = (WORLDS[self.theme][k] for k in ("walls", "floor"))
            self.changed()

    # ---- input ----
    def handle(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and not self.drag:
            self.press(e.pos)
        elif e.type == pygame.MOUSEMOTION and self.drag:
            self.motion(e.pos, e.rel)
        elif (e.type == pygame.MOUSEBUTTONUP and e.button == 1) or e.type == pygame.WINDOWFOCUSLOST:
            self.release()
        elif e.type == pygame.MOUSEWHEEL:
            if PANEL.collidepoint(pygame.mouse.get_pos()):
                self.scroll_panel((e.x - e.y) * 60)
            else:
                self.cam.move(e.x * 60, -e.y * 60)
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                self.back()
            elif e.key in (pygame.K_DELETE, pygame.K_BACKSPACE) and self.sel and not self.drag:
                self.remove()

    def press(self, pos):
        if MENU.collidepoint(pos):
            self.back()
        elif PLAY.collidepoint(pos):
            problem = self.room.problem()
            if problem:
                self.say(problem)
            else:
                self.game.play(self.data, self.game.edit)
        elif self.sel and REMOVE.collidepoint(pos):
            self.remove()
        elif self.sel and self.sel[0] == "furniture" and TURN.collidepoint(pos):
            self.turn()
        elif any(r.collidepoint(pos) for r in TABS.values()):
            self.tab = next(n for n, r in TABS.items() if r.collidepoint(pos))
        elif BEFORE.collidepoint(pos):
            self.change_theme(-1)
        elif AFTER.collidepoint(pos) or THEME.collidepoint(pos):
            self.change_theme(1)
        elif PANEL.collidepoint(pos):
            if self.tab == "Room":
                n = pos[0] // CELL
                if n < len(SETTINGS):
                    self.setting(SETTINGS[n])
            else:
                n = int((pos[0] + self.scroll[self.tab]) // CELL)
                name = self.names()[n] if n < len(self.names()) else None
                self.drag = {"what": "panel", "name": name, "start": pos}
        else:
            self.grab(pos)

    def grab(self, pos):
        x, y = self.cam.world(pos)
        things = self.data["things"]
        near = [n for n, t in enumerate(things)
                if body(t[0]).move(*self.room.px(*t[1:])).inflate(16, 16).collidepoint(x, y)]
        if near:
            n = min(near, key=lambda n: abs(self.room.px(*things[n][1:])[0] - x) + abs(self.room.px(*things[n][1:])[1] - 20 - y))
            px, py = self.room.px(*things[n][1:])
            self.sel = ("things", n)
            self.drag = {"what": "thing", "name": things[n][0], "from": n, "off": (px - x, py - y), "pos": pos, "start": pos}
            return
        for p in reversed(self.room.order):
            if self.room.covers(p, x, y):
                px, py = self.room.px(p.x, 0, p.z)
                self.sel = ("furniture", self.room.pieces.index(p))
                self.drag = {"what": "piece", "name": p.name, "from": p, "flip": p.flip, "off": (px - x, py - y),
                             "pos": pos, "start": pos}
                return
        self.sel = None
        self.cam.speed = (0, 0)
        self.drag = {"what": "swipe"}

    def motion(self, pos, rel):
        d = self.drag
        if d["what"] == "swipe":
            self.cam.swipe(rel)
        elif d["what"] == "scroll":
            if d["name"] and pos[1] < TABS["Room"].y:        # pulled out of the panel after all
                self.take(d["name"], pos)
            else:
                self.scroll_panel(-rel[0])
        elif d["what"] == "panel":
            dx, dy = pos[0] - d["start"][0], pos[1] - d["start"][1]
            if d["name"] and dy < -TAP and -dy > abs(dx):
                self.take(d["name"], pos)
            elif abs(dx) > TAP:
                d["what"] = "scroll"
                self.scroll_panel(-dx)
        else:
            d["pos"] = pos
            if max(abs(pos[0] - d["start"][0]), abs(pos[1] - d["start"][1])) > TAP / 2:
                d["moved"] = True

    def scroll_panel(self, dx):
        if self.tab in self.scroll:
            most = max(0, len(self.names()) * CELL - SCREEN_W)
            self.scroll[self.tab] = min(max(self.scroll[self.tab] + dx, 0), most)

    def take(self, name, pos):
        """A new piece or thing comes out of the panel."""
        self.sel = None
        if self.tab == "Things":
            self.drag = {"what": "thing", "name": name, "from": None, "off": (0, 0), "pos": pos, "start": pos, "moved": True}
        else:
            k = FURNITURE[name]
            self.drag = {"what": "piece", "name": name, "from": None, "flip": False,
                         "off": ((k.d - k.w) * 50, -(k.w + k.d) * 25), "pos": pos, "start": pos, "moved": True}

    def target(self, d):
        """Where the dragged piece would stand, snapped to the floor grid or to the nearer wall."""
        room = self.room
        x, y = self.cam.world(d["pos"])
        x, y = x + d["off"][0] - room.ox, y + d["off"][1] - room.oy
        k, flip = FURNITURE[d["name"]], d["flip"]
        if "floor" not in k.layers and "rug" not in k.layers:
            flip = x < 0
            along = round((abs(x) / 100 - (0 if d["from"] else k.w / 2)) / STEP) * STEP
            along = min(max(along, 0), (room.d if flip else room.w) - k.w)
            return Piece(d["name"], 0 if flip else along, along if flip else 0, flip)
        w, dep = (k.d, k.w) if flip else (k.w, k.d)
        gx, gz = (x / 100 + y / 50) / 2, (y / 50 - x / 100) / 2
        gx, gz = (min(max(round(g / STEP) * STEP, 0), size - s) for g, size, s in ((gx, room.w, w), (gz, room.d, dep)))
        return Piece(d["name"], gx, gz, flip)

    def release(self):
        d, self.drag = self.drag, None
        if not d:
            return
        if d["what"] == "panel" and d["name"]:
            self.add(d["name"])
        elif d["what"] == "piece" and d.get("moved"):
            p = self.target(d)
            if d["pos"][1] > PANEL.y and d["from"] is None:
                return                                   # put back into the panel
            if self.room.fits(p, ignore=d["from"]):
                self.put(p, d["from"])
            else:
                self.say("There is no space for it here")
                audio.play("drop")
        elif d["what"] == "thing" and d.get("moved"):
            if d["pos"][1] > PANEL.y and d["from"] is None:
                return
            x, y = self.cam.world(d["pos"])
            self.put_thing(d["name"], x + d["off"][0], y + d["off"][1], d["from"])

    def put(self, p, old=None):
        entry = [p.name, p.x, p.z, int(p.flip)]
        if old:
            n = self.room.pieces.index(old)
            self.data["furniture"][n] = entry
        else:
            n = len(self.data["furniture"])
            self.data["furniture"].append(entry)
        self.sel = ("furniture", n)
        audio.play("pick")
        self.changed()

    def put_thing(self, name, x, y, old=None):
        """Things land on the nearest free spot, never on top of each other."""
        things = self.data["things"]
        taken = [body(t[0]).move(*self.room.px(*t[1:])) for n, t in enumerate(things) if n != old]
        spot = self.room.settle(name, x, y, taken)
        if not spot:
            self.say("The room is full")
            return
        entry = [name, *spot[2]]
        if old is None:
            things.append(entry)
            old = len(things) - 1
        else:
            things[old] = entry
        self.sel = ("things", old)
        audio.play("pick")
        self.game.save_rooms()

    def add(self, name):
        """A tap in the panel: put it at the free place nearest to the middle of the view."""
        cx, cy = self.cam.world((SCREEN_W / 2, TABS["Room"].y / 2 + 40))
        if self.tab == "Things":
            self.put_thing(name, cx, cy)
            return
        k, best = FURNITURE[name], None
        wall = "floor" not in k.layers and "rug" not in k.layers
        for flip in (0, 1):
            w, dep = (k.d, k.w) if flip else (k.w, k.d)
            xs = [0] if wall and flip else [i * STEP for i in range(int((self.room.w - w) / STEP) + 1)]
            zs = [0] if wall and not flip else [i * STEP for i in range(int((self.room.d - dep) / STEP) + 1)]
            for x in xs:
                for z in zs:
                    p = Piece(name, x, z, flip)
                    px, py = self.room.px((p.x + p.x1) / 2, 0, (p.z + p.z1) / 2)
                    far = (px - cx) ** 2 + (py - cy) ** 2
                    if (best is None or far < best[0]) and self.room.fits(p):
                        best = (far, p)
            if best and not wall:
                break
        if best:
            self.put(best[1])
        else:
            self.say("There is no space for it: make the room bigger")

    def turn(self):
        old = self.room.pieces[self.sel[1]]
        if "floor" not in old.kind.layers and "rug" not in old.kind.layers:
            side = self.room.w if old.flip else self.room.d
            along = min(old.z if old.flip else old.x, side - old.kind.w)
            new = Piece(old.name, along if old.flip else 0, 0 if old.flip else along, not old.flip)
        else:
            w, d = (old.kind.w, old.kind.d) if old.flip else (old.kind.d, old.kind.w)
            new = Piece(old.name, min(old.x, self.room.w - w), min(old.z, self.room.d - d), not old.flip)
        if self.room.fits(new, ignore=old):
            self.put(new, old)
        else:
            self.say("There is no space to turn it here")

    def remove(self):
        what, n = self.sel
        del self.data[what][n]
        self.sel = None
        audio.play("drop")
        self.changed()

    def setting(self, name):
        d = self.data
        self.sel = None
        if name == "Mess up":
            d["things"] = self.room.scatter([t[0] for t in d["things"]])
        elif name == "Walls":
            d["walls"] = (d["walls"] + 1) % len(WALLS)
        elif name == "Floor":
            d["floor"] = (d["floor"] + 1) % len(FLOORS)
        else:
            side = "w" if name.startswith("Width") else "d"
            size = d[side] + (1 if name.endswith("+") else -1)
            if not MIN_SIZE <= size <= MAX_SIZE:
                self.say(f"A room is {MIN_SIZE} to {MAX_SIZE} steps long")
                return
            if any((p.x1 if side == "w" else p.z1) > size + .01 for p in self.room.pieces):
                self.say("Move the furniture away from the edge first")
                return
            d[side] = size
        self.changed()

    # ---- picture ----
    def update(self, dt):
        self.message_for = max(0, self.message_for - dt)
        d = self.drag
        if d and d["what"] in ("thing", "piece") and d.get("moved"):
            if d["pos"][1] < TABS["Room"].y:
                self.cam.edge(d["pos"], dt)
        else:
            self.cam.update(dt, bool(d) and d["what"] == "swipe")

    def icon(self, name):
        if name not in self.icons:
            im = pictures(name, False)[0].copy() if name in FURNITURE else picture(name, False)
            if name in FURNITURE and pictures(name, False)[1]:
                im.blit(pictures(name, False)[1], (0, 0))
            im = im.subsurface(im.get_bounding_rect())
            k = min(130 / im.get_width(), 96 / im.get_height(), 1)
            self.icons[name] = pygame.transform.smoothscale_by(im, k)
        return self.icons[name]

    def draw(self, screen):
        cam, room, d = self.cam, self.room, self.drag
        view = cam.view()
        screen.fill(room.sky)
        screen.blit(self.image, (-view.x, -view.y))
        moving = d if d and d.get("moved") else None
        if self.sel and self.sel[0] == "furniture" and not moving:
            p = room.pieces[self.sel[1]]
            mask = pygame.mask.from_surface(pictures(p.name, p.flip)[0])
            x, y = room.corner(p)
            line = [(a + x - cam.x, b + y - cam.y) for a, b in mask.outline(3)]
            if len(line) > 2:
                pygame.draw.lines(screen, GOLD, True, line, 7)
        for n, t in sorted(enumerate(self.data["things"]), key=lambda q: room.px(*q[1][1:])[1]):
            if moving and moving["what"] == "thing" and moving["from"] == n:
                continue
            x, y = room.px(*t[1:])
            x, y = x - cam.x, y - cam.y
            if self.sel == ("things", n):
                pygame.draw.rect(screen, GOLD, body(t[0]).move(x, y).inflate(18, 18), 6, border_radius=18)
            screen.blit(picture(t[0], False), (x - ANCHOR[0], y - ANCHOR[1]))
        if moving and moving["what"] == "piece":
            p = self.target(moving)
            back, front, _, _ = pictures(p.name, p.flip)
            x, y = room.corner(p)
            ok = room.fits(p, ignore=moving["from"])
            for im in (back, front):
                if im:
                    im = im.copy()
                    if not ok:
                        im.fill((255, 110, 110), special_flags=pygame.BLEND_RGB_MULT)
                    im.set_alpha(210)
                    screen.blit(im, (x - cam.x, y - cam.y))
        elif moving and moving["what"] == "thing":
            x, y = moving["pos"][0] + moving["off"][0], moving["pos"][1] + moving["off"][1]
            screen.blit(picture(moving["name"], False), (x - ANCHOR[0], y - ANCHOR[1]))

        button(screen, MENU, "Done", size=30)
        button(screen, PLAY, "Play", GOLD)
        if self.sel and not moving:
            if self.sel[0] == "furniture":
                button(screen, TURN, "Turn", size=30)
            button(screen, REMOVE, "Remove", CORAL, size=30)
        pygame.draw.rect(screen, INK, PANEL.inflate(0, 10))
        pygame.draw.rect(screen, WHITE, PANEL)
        for name, r in TABS.items():
            button(screen, r, name, GOLD if name == self.tab else WHITE, size=28)
        button(screen, THEME, WORLDS[self.theme]["name"], light(GOLD, .5), 26)
        for r, s in ((BEFORE, -1), (AFTER, 1)):
            button(screen, r, "")
            pygame.draw.polygon(screen, INK, [(r.centerx - 8 * s, r.centery - 13), (r.centerx - 8 * s, r.centery + 13), (r.centerx + 12 * s, r.centery)])
        if self.tab == "Room":
            values = [None, self.data["w"], None, self.data["d"]]
            for n, name in enumerate(SETTINGS):
                r = pygame.Rect(n * CELL + 12, PANEL.y + 34, CELL - 24, 74)
                button(screen, r, name, light(GOLD, .5), size=28)
                if n in (1, 3):
                    text(screen, f"now {values[n]}", (r.x - 12, r.bottom + 26), 26)
        else:
            for n, name in enumerate(self.names()):
                x = n * CELL - self.scroll[self.tab]
                if -CELL < x < SCREEN_W:
                    im = self.icon(name)
                    screen.blit(im, im.get_rect(center=(x + CELL // 2, PANEL.y + 66)))
                    text(screen, FURNITURE[name].label if self.tab == "Furniture" else name.capitalize(),
                         (x + CELL // 2, PANEL.y + 144), 20)
        if self.message_for:
            toast(screen, self.message, 140)

"""The levels, in the order they are played. Their things are scattered anew for every game."""
import random

from .items import THINGS
from .room import STEP, Piece, Room

BUILD_AFTER = 10         # so many finished levels open the room builder


def _room(name, w, d, walls, floor, furniture, **things):
    names = [n.replace("_", " ") for n, count in things.items() for _ in range(count)]
    return {"name": name, "w": w, "d": d, "walls": walls, "floor": floor, "furniture": furniture, "scatter": names}


ROOMS = [
    _room("Nursery", 4, 4, 4, 2, [
        ["window", .9, 0, 0], ["bed", 1.2, 0, 0], ["plant", 3.2, .1, 0], ["crate", .1, 1.0, 1], ["picture", 0, 2.2, 1],
        ["rug", 1.5, 2.0, 0]],
          star_block=1, heart_block=1, ball=2, brown_teddy=1, pink_pillow=1),
    _room("Study", 5, 4, 3, 0, [
        ["shelf", .6, 0, 0], ["bookcase", 2.9, 0, 0], ["lamp", 4.45, .1, 0], ["window", 0, .4, 1], ["desk", 0, .6, 1],
        ["stool", 1.0, 1.1, 0], ["basket", .1, 2.6, 0], ["rug", 2.0, 1.6, 0]],
          red_book=2, blue_book=2, yellow_book=2, green_book=1, teal_mug=1, purple_sock=2),
    _room("Bathroom", 5, 5, 2, 1, [
        ["window", .6, 0, 0], ["bathtub", .6, .1, 0], ["shelf", 2.8, 0, 0], ["basket", 2.7, .1, 0], ["plant", 4.2, .1, 0],
        ["mat", .1, 1.8, 1], ["picture", 0, 1.9, 1], ["stool", .2, 3.5, 0]],
          duck=2, red_shirt=1, green_shirt=1, purple_sock=1, pink_sock=1, red_shoes=1, blue_shoes=1, red_book=2,
          yellow_book=1, green_book=1),
    _room("Bedroom", 6, 5, 0, 0, [
        ["plant", .2, .2, 0], ["shelf", 1.5, 0, 0], ["bed", 1.7, 0, 0], ["picture", 3.5, 0, 0], ["crate", 3.5, .1, 0],
        ["bookcase", 4.5, 0, 0], ["window", 0, 1.2, 1], ["desk", 0, 1.4, 1], ["stool", 1.0, 2.0, 0],
        ["basket", .15, 3.9, 0], ["rug", 3.0, 2.6, 0]],
          red_book=2, blue_book=2, yellow_book=1, green_book=1, red_shirt=1, purple_sock=2, star_block=1, heart_block=1,
          ball=1, brown_teddy=1, pink_pillow=1, teal_mug=1),
    _room("Playroom", 7, 6, 4, 2, [
        ["window", .5, 0, 0], ["crate", .3, .1, 0], ["crate", 1.5, .1, 0], ["bookcase", 2.7, 0, 0], ["sofa", 4.4, .1, 0],
        ["picture", 5.0, 0, 0], ["crate", .1, 1.2, 1], ["shelf", 0, 2.6, 1], ["mat", .1, 2.7, 1], ["basket", .1, 4.6, 0],
        ["rug", 2.2, 2.2, 0], ["table", 4.6, 3.0, 0], ["stool", 4.0, 3.2, 0]],
          star_block=3, heart_block=3, ball=4, brown_teddy=1, pink_pillow=1, mint_pillow=1, red_book=1, blue_book=1,
          yellow_book=1, red_shoes=1, apple=1, orange=1, pink_sock=1),
    _room("Living room", 8, 7, 1, 0, [
        ["bookcase", .3, 0, 0], ["window", 2.2, 0, 0], ["sofa", 2.0, .1, 0], ["lamp", 4.6, .1, 0], ["shelf", 5.4, 0, 0],
        ["tv", 5.5, 0, 0], ["plant", 7.3, .1, 0], ["window", 0, 1.0, 1], ["sofa", .1, 1.0, 1], ["picture", 0, 3.7, 1],
        ["crate", .1, 3.7, 1], ["mat", .1, 5.5, 1], ["table", 4.6, 2.6, 0], ["stool", 4.0, 3.0, 0], ["rug", 2.0, 2.0, 0],
        ["plant", .2, 4.8, 0]],
          red_book=2, blue_book=2, yellow_book=2, green_book=2, star_block=1, heart_block=1, ball=1, pink_pillow=2,
          mint_pillow=1, brown_teddy=1, blue_teddy=1, red_shoes=1, blue_shoes=1, apple=2, orange=1, red_mug=1),
    _room("Kitchen", 8, 6, 3, 1, [
        ["fridge", .2, 0, 0], ["counter", 1.2, 0, 0], ["window", 1.5, 0, 0], ["counter", 3.6, 0, 0], ["shelf", 3.8, 0, 0],
        ["plant", 6.1, .1, 0], ["bookcase", 0, .9, 1], ["basket", .1, 2.7, 0], ["window", 0, 2.9, 1], ["mat", .1, 3.9, 1],
        ["table", 3.0, 2.4, 0], ["stool", 2.3, 2.7, 0], ["stool", 3.5, 3.7, 0], ["table", 5.6, 3.2, 1]],
          plate=6, teal_mug=2, red_mug=3, apple=3, orange=3, red_book=2, yellow_book=2, green_shirt=1, pink_sock=2,
          red_shoes=1, blue_shoes=1),
    _room("Library", 9, 7, 0, 0, [
        ["bookcase", .2, 0, 0], ["bookcase", 1.9, 0, 0], ["bookcase", 3.6, 0, 0], ["window", 5.2, 0, 0], ["desk", 5.5, 0, 0],
        ["bookcase", 7.2, 0, 0], ["lamp", 8.3, .7, 0], ["bookcase", 0, .7, 1], ["window", 0, 2.4, 1], ["sofa", .1, 2.4, 1],
        ["bookcase", 0, 5.1, 1], ["stool", 3.0, 2.9, 0], ["table", 3.6, 2.6, 0], ["rug", 5.9, 2.4, 0], ["plant", 8.2, 5.9, 0]],
          red_book=6, blue_book=6, yellow_book=6, green_book=6, teal_mug=1, red_mug=1, blue_teddy=1, pink_pillow=1,
          mint_pillow=1, apple=2, orange=1),
    _room("Cafe", 10, 8, 1, 1, [
        ["fridge", .2, 0, 0], ["counter", 1.2, 0, 0], ["window", 2.5, 0, 0], ["counter", 3.6, 0, 0], ["shelf", 6.2, 0, 0],
        ["sofa", 6.2, .1, 0], ["plant", 9.2, .1, 0], ["window", 0, 1.5, 1], ["sofa", .1, 1.5, 1], ["picture", 0, 4.5, 1],
        ["mat", .1, 4.4, 1], ["basket", .1, 6.2, 0], ["stool", 2.4, 2.9, 0], ["table", 3.0, 2.6, 0], ["stool", 5.5, 3.1, 0],
        ["table", 6.2, 2.8, 0], ["stool", 8.0, 3.1, 0], ["stool", 3.7, 5.5, 0], ["table", 4.4, 5.2, 0], ["rug", 7.2, 5.0, 0]],
          plate=6, teal_mug=3, red_mug=3, apple=5, orange=4, pink_pillow=2, mint_pillow=2, brown_teddy=1, blue_teddy=1,
          red_shoes=1, blue_shoes=1, green_shirt=1, pink_sock=2, red_book=2, blue_book=2),
    _room("Big loft", 12, 10, 2, 0, [
        ["shelf", .7, 0, 0], ["bed", .9, 0, 0], ["lamp", 2.7, .1, 0], ["bookcase", 3.4, 0, 0], ["window", 5.1, 0, 0],
        ["sofa", 5.0, .1, 0], ["fridge", 7.9, 0, 0], ["counter", 8.8, 0, 0], ["window", 9.0, 0, 0], ["plant", 11.3, .1, 0],
        ["crate", .1, 2.2, 1], ["window", 0, 3.4, 1], ["desk", 0, 3.6, 1], ["stool", 1.0, 4.0, 0], ["picture", 0, 5.5, 1],
        ["basket", .1, 5.5, 0], ["bathtub", .1, 6.6, 1], ["mat", .1, 8.6, 1], ["rug", 5.2, 1.9, 0], ["table", 8.6, 2.4, 0],
        ["stool", 9.1, 3.8, 0], ["tv", 3.6, 4.6, 1], ["rug", 4.6, 4.9, 0], ["sofa", 5.6, 7.4, 0], ["plant", 8.3, 7.4, 0],
        ["crate", 9.4, 6.4, 0]],
          red_book=3, blue_book=3, yellow_book=3, green_book=3, red_shirt=1, green_shirt=1, purple_sock=1, pink_sock=1,
          star_block=2, heart_block=2, ball=2, brown_teddy=2, blue_teddy=1, pink_pillow=2, mint_pillow=2, teal_mug=2,
          red_mug=1, red_shoes=1, blue_shoes=1, plate=3, apple=2, orange=1, duck=2),
]


def _place(room, name, rnd):
    """A free place for one more piece: tall ones and those for the wall at a wall, low ones anywhere."""
    kind = Piece(name, 0, 0, 0).kind
    hung, away = "floor" not in kind.layers and "rug" not in kind.layers, 1.5 if "rug" in kind.layers else .1
    places = []
    for flip in (0, 1):
        w, d = (kind.d, kind.w) if flip else (kind.w, kind.d)
        xs = [i * STEP + away for i in range(int((room.w - w - away) / STEP) + 1)]
        zs = [i * STEP + away for i in range(int((room.d - d - away) / STEP) + 1)]
        wall = 0 if hung or "wall" in kind.layers else .1
        if "rug" not in kind.layers:
            places += [(wall, z, 1) for z in zs] if flip else [(x, wall, 0) for x in xs]
        if kind.h < 1.25 and not hung:
            places += [(x, z, flip) for x in xs if x > 1.7 for z in zs if z > 1.7]
    rnd.shuffle(places)
    for gap in (.45, .2, 0):         # with room to walk around it, if there is any
        for x, z, flip in places:
            p = Piece(name, x, z, flip)
            if not room.fits(p):
                continue
            p.x, p.z, p.x1, p.z1 = p.x - gap, p.z - gap, p.x1 + gap, p.z1 + gap
            if not any(p.hits(q) for q in room.pieces):
                return [name, round(x, 2), round(z, 2), flip]
    raise ValueError(f"no space for {name} in {room.data['name']}")


def _world(world, walls, floor, *levels):
    """Levels of one theme: (name, w, d, number of things, furniture). Always furnished the same way."""
    for name, w, d, count, furniture in levels:
        rnd = random.Random(name)
        data = {"name": name, "world": world, "w": w, "d": d, "walls": walls, "floor": floor, "furniture": [], "scatter": []}
        room = Room(data)
        for piece in furniture.split(", "):
            piece, _, times = piece.partition(" x")
            for _ in range(int(times or 1)):
                data["furniture"].append(_place(room, piece, rnd))
                room.pieces = [Piece(*f) for f in data["furniture"]]
        kinds = [kind for kind, *_ in room.slots()]
        for kind in rnd.sample(kinds, count):
            data["scatter"].append(rnd.choice([n for n, (k, _) in THINGS.items() if k == kind]))
        ROOMS.append(data)


# big pieces come first, so that the small ones fill the gaps
_world("Space", 5, 3,
       ("Rocket cabin", 6, 5, 12, "ufo, launch pad, console, planet shelf x2, porthole x2, crate"),
       ("Moon base", 7, 6, 17, "ufo, launch pad x2, console, sofa, planet shelf x2, porthole x2, basket"),
       ("Alien school", 8, 6, 22, "bookcase, ufo x2, console, launch pad, desk, planet shelf x2, porthole x2, crate"),
       ("Star kitchen", 9, 7, 28, "fridge, counter x2, ufo, table x2, launch pad, console, planet shelf x3, porthole x2, stool x3"),
       ("Space station", 11, 9, 36, "ufo x3, launch pad x3, console x2, bed, sofa, planet shelf x4, porthole x3, crate, stool x2"))
_world("Under water", 6, 4,
       ("Mermaid cave", 6, 5, 12, "aquarium, clam, coral, seaweed x3, porthole x2, crate"),
       ("Coral garden", 7, 6, 18, "clam x2, coral x3, seaweed x4, porthole x2, chest"),
       ("Fish school", 8, 7, 24, "aquarium x2, bookcase, coral x2, clam, desk, shelf, porthole x2, seaweed x3"),
       ("Sunken ship", 9, 7, 30, "aquarium, chest x2, barrel x3, clam x2, coral x2, cannon, wheel, porthole x2, seaweed x3"),
       ("Neptune's palace", 11, 9, 38, "throne, aquarium x3, clam x3, coral x3, bathtub, sofa, porthole x4, seaweed x5, shelf"))
_world("Dinosaur jungle", 7, 5,
       ("Egg nursery", 6, 6, 14, "nest x3, log, palm x2, window, plant x2"),
       ("Bone camp", 7, 6, 19, "dig site x3, nest, log, palm x2, crate, window, plant"),
       ("Volcano valley", 8, 8, 24, "volcano, nest x2, log x3, dig site x2, palm x3, plant x2, basket"),
       ("Dino school", 9, 8, 30, "bookcase x2, log x3, dig site x2, nest x2, desk, shelf, palm x2, window x2, stool x2"),
       ("Lost world", 12, 9, 40, "volcano x2, nest x4, log x4, dig site x3, palm x5, plant x3, table, picture"))
_world("Witch's house", 8, 6,
       ("Potion kitchen", 6, 6, 14, "cauldron, hay, potion shelf x3, table, cobweb, stool, basket"),
       ("Haunted attic", 7, 6, 20, "wardrobe x2, bookcase, hay x2, cauldron, potion shelf, cobweb x2, crate"),
       ("Pumpkin party", 8, 7, 25, "hay x5, cauldron x2, table x2, wardrobe, potion shelf x2, cobweb x2, stool x2"),
       ("Magic library", 9, 8, 32, "bookcase x3, wardrobe, potion shelf x2, desk, cauldron, hay, sofa, lamp x2, cobweb x2, rug"),
       ("Ghost castle", 12, 9, 40, "wardrobe x4, throne, bookcase, bed, hay x3, cauldron x3, potion shelf x3, cobweb, torch x2, table"))
_world("Candy land", 9, 7,
       ("Sweet shop", 6, 6, 15, "candy jar x2, lolly stand, cake, candy cane x2, ice cream, shelf, window"),
       ("Cake bakery", 8, 6, 21, "cake x2, counter, table, lolly stand, candy jar, candy cane x2, window x2, stool x2"),
       ("Lollipop park", 8, 8, 27, "lolly stand x4, candy jar x3, cake, sofa, candy cane x4, ice cream x2, rug"),
       ("Gummy bear house", 9, 8, 33, "bed, sofa, candy jar x5, cake, lolly stand x2, table, candy cane x3, window x2, shelf, mat"),
       ("Sugar palace", 12, 10, 42, "throne, cake x4, lolly stand x3, candy jar x4, ice cream x4, candy cane x5, sofa, window x3, rug"))
_world("Pirates", 10, 8,
       ("Captain's cabin", 7, 5, 15, "bed, chest, barrel, perch, desk, wheel, porthole, shelf"),
       ("Treasure room", 7, 7, 21, "chest x4, barrel x2, perch, cannon, porthole x2, crate"),
       ("Parrot island", 9, 7, 26, "perch x5, palm x4, chest x2, barrel x2, coral, wheel, porthole"),
       ("Ship's kitchen", 9, 8, 34, "counter x2, fridge, table x3, barrel x3, chest, perch, stool x4, wheel, porthole x3"),
       ("Pirate ship", 12, 9, 42, "chest x4, barrel x4, perch x3, cannon x4, bed, aquarium, palm x2, wheel x2, porthole x4, basket"))
_world("Knights and dragons", 11, 9,
       ("Knight's room", 6, 6, 14, "bed, pillar, hoard, armory x2, torch x2, crate, mat"),
       ("Armory", 8, 7, 20, "armory x4, pillar x3, hoard, chest, torch x3, basket"),
       ("Dragon den", 9, 8, 27, "hoard x4, chest x2, nest x2, armory, torch x3, pillar"),
       ("Banquet hall", 10, 8, 35, "throne x2, table x4, counter, barrel x2, pillar x2, armory x3, torch x3, stool x4, hoard"),
       ("Royal castle", 12, 10, 44, "throne x2, hoard x3, pillar x5, bookcase, bed, armory x4, chest x2, cannon, torch x4, sofa, rug"))
_world("Ice world", 12, 10,
       ("Penguin beach", 7, 6, 14, "floe x3, ice hole, snowman, mitten line, window"),
       ("Snow school", 8, 7, 22, "bookcase, floe x2, ice hole, mitten line x2, desk, snowman x2, mat, window, crate"),
       ("Igloo village", 9, 9, 28, "igloo x2, floe x3, ice hole x2, snowman x3, mitten line x2, basket"),
       ("Winter party", 10, 9, 36, "igloo, cake, table x2, floe x3, ice hole x2, sofa, mitten line x3, snowman x3, launch pad, window"),
       ("Snow palace", 12, 10, 45, "wardrobe, throne, aquarium, igloo, bed, mitten line x3, floe x5, ice hole x3, pillar x3, snowman x4, cake"))

"""The levels, in the order they are played. Their things are scattered anew for every game."""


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

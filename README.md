# Tidy Room

A relaxing puzzle game in cartoon rooms, written in Python with pygame. Swipe around rooms that are
bigger than the screen, pick up what is lying about and put it where it belongs. There is no way to
lose, and no clock unless you want one. 200 levels lead from a tiny nursery through 33 worlds: space, dinosaurs,
pirates, a robot factory, Ancient Egypt, a circus, a monster world, unicorn clouds and many more. Ten finished
levels unlock building your own rooms.

![The living room](screenshots/room.png)
![Some of the worlds](screenshots/worlds.png)

**Play it in the browser: <https://esoring.github.io/tidy-room2/>**

All pictures and sounds are made in code. The only asset file is the font (Fredoka, see
`tidyroom/fonts/OFL.txt`).

## Running

```bash
pip install pygame-ce
python main.py
```

## Playing

- **Look around:** swipe on an empty part of the room (or use the mouse wheel).
- **Tidy:** drag a thing to its place. The place glows when you come near, or after three seconds of
  holding; an arrow points to it when it is out of view. Near the edge of the screen the room scrolls.
- **No stacking:** a thing never lands on an untidied one but beside it, and a place stays blocked
  while something untidy lies on it.
- **Find one** shows you a thing that is still lying about.
- **Keyboard:** arrow keys or Tab choose a thing, Space or Enter tidies it, Escape goes back. In the menu, arrow
  keys scroll, Enter plays the next level and M changes the mode.

## Modes

The **Mode** button in the menu switches between them:

- **Relax:** no clock.
- **Stopwatch:** shows your time and keeps the best one for every level.
- **Night:** the room is dark, and a lamp follows your finger or mouse.

**Surprise** makes a new random room from one of the worlds each time.

## Levels

Finishing a level opens the next one. Finished levels keep a star and can be played again; the things lie
somewhere else each time. A level you leave half tidied waits for you as you left it (the last eight are kept). The levels are in `tidyroom/rooms.py`: the first ten are laid out by hand, the
others list their furniture and are furnished by the game, always in the same way.

## Building a room

Once the first ten levels are done, choose **My rooms** and **Build a room**, then drag furniture and things out of the panel, or tap them. The arrows
beside the tabs choose the world they come from. Tap something in
the room to turn or remove it. Under **Room** you change the size (4 to 12 steps each way), walls and
floor, and **Mess up** scatters the things. Rooms are saved by themselves: in the browser they stay in
that one browser, on a computer they are in the `saves/` folder.

## Playing in a browser

```bash
pip install pygbag
python tools/build_web.py --docs
```

This rebuilds the `docs/` folder. GitHub Pages publishes the `main` branch, and `index.html` in the
main folder forwards to `docs/`, so commit and push `docs/` to update the online game. To try it on your own computer, run the next line and open
<http://127.0.0.1:8000/> (not `localhost`):

```bash
python -m http.server -d docs 8000
```

## The code

- `tidyroom/art.py`: the cartoon look (outlines, shading, room perspective)
- `tidyroom/furniture.py`: the furniture, what belongs in it and where things can lie on it
- `tidyroom/items.py`: the things to tidy
- `tidyroom/themed_furniture.py`, `themed_items.py`: the same for the 25 later worlds
- `tidyroom/rooms.py`: the levels and the surprise rooms
- `tidyroom/room.py`: how a room works and is painted
- `tidyroom/menu.py`, `play.py`, `editor.py`: the three screens; `ui.py`: buttons and swiping
- `tidyroom/game.py`: the main loop and the player's rooms; `store.py`: saving; `audio.py`: the sounds
- `tests/play.py`: plays every level and builds a room, without a window; `1/4` to `4/4` as the second
  argument split it into parts that can run at the same time

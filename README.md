# Tidy Room

A small, relaxing puzzle game in a cartoon bedroom, written in Python with pygame. Pick up the
12 things lying around and put them where they belong. There is no timer, no score and no way to lose.

![The untidy bedroom](screenshots/room.png)

**Play it in the browser: <https://esoring.github.io/tidy-room2/>**

All pictures and sounds are made in code. The only asset file is the font (Fredoka, see
`tidyroom/fonts/OFL.txt`).

## Running

```bash
pip install pygame-ce
python main.py
```

## Controls

- **Mouse or finger:** drag a thing to its place. The place glows when you come near, or after you
  have held the thing for three seconds. Dropped anywhere else, the thing just lies there.
- **Keyboard:** arrow keys or Tab choose a thing, Space or Enter tidies it.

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
- `tidyroom/room.py`: the bedroom and its furniture
- `tidyroom/items.py`: the things to tidy, where they start and where they belong
- `tidyroom/game.py`: the rules and the screen
- `tidyroom/audio.py`: the sounds
- `tests/play.py`: plays the whole game without a window

"""Tidy Room - a small, relaxing puzzle game.

Play on a computer:
    pip install pygame-ce
    python main.py

Build for the browser:
    pip install pygbag
    python tools/build_web.py --docs
"""
import asyncio

from tidyroom.game import Game


async def main():
    await Game().run()


asyncio.run(main())

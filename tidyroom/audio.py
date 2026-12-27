"""Soft sounds, made in code. Without an audio device the game stays silent."""
import array
import math

import pygame

RATE = 22050
_sounds = {}


def _notes(notes, gap, length, vol=0.16):
    """Marimba-like notes (MIDI numbers), one every gap seconds."""
    out = [0.0] * int(RATE * (gap * (len(notes) - 1) + length))
    for i, n in enumerate(notes):
        w = 440 * 2 ** ((n - 69) / 12) * math.tau / RATE
        start = int(i * gap * RATE)
        for k in range(int(length * RATE)):
            t = k / RATE
            env = min(1, t * 200) * math.exp(-7 * t) * min(1, (length - t) * 20)
            out[start + k] += vol * env * (math.sin(w * k) + 0.25 * math.exp(-20 * t) * math.sin(4 * w * k))
    data = array.array("h", (max(-32767, min(32767, int(v * 32767))) for v in out))
    return pygame.mixer.Sound(buffer=data.tobytes())


def init():
    try:
        pygame.mixer.init(RATE, -16, 1, 512)
        _sounds["pick"] = _notes([67], 0, .2, .1)
        _sounds["drop"] = _notes([55], 0, .25, .12)
        for i in range(12):      # each tidied thing sounds a little higher
            n = 60 + 12 * (i // 5) + (0, 2, 4, 7, 9)[i % 5]
            _sounds[f"tidy{i}"] = _notes([n, n + 7], .09, .6)
        _sounds["done"] = _notes([60, 64, 67, 72, 76, 79, 84], .12, 1.0)
    except pygame.error:
        _sounds.clear()


def play(name):
    if name in _sounds:
        _sounds[name].play()

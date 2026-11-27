"""Draws ODE's mouse pointer (mouse/m.png and the backup mouse/m.bk.png).

Run: python tools/make_cursor.py
"""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import ODE  # noqa: E402  (sets the pygame banner off)
import pygame  # noqa: E402

pygame.init()
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mouse")
os.makedirs(here, exist_ok=True)
img = ODE._arrow_cursor()
pygame.image.save(img, os.path.join(here, "m.png"))
pygame.image.save(img, os.path.join(here, "m.bk.png"))
print("saved", os.path.abspath(here))

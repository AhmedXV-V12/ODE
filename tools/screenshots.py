"""Renders the pictures in docs/screenshots from examples/showcase.py
(no screen needed). Run: python tools/screenshots.py
"""
import os
import sys
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "examples"))

import ODE as M  # noqa: E402
import pygame  # noqa: E402
import showcase  # noqa: E402

OUT = os.path.join(ROOT, "docs", "screenshots")
os.makedirs(OUT, exist_ok=True)
E = pygame.event.Event


def move(p):
    return E(pygame.MOUSEMOTION, pos=p, rel=(0, 0), buttons=(0, 0, 0))


def click(p):
    return [move(p), E(pygame.MOUSEBUTTONDOWN, pos=p, button=1), E(pygame.MOUSEBUTTONUP, pos=p, button=1)]


def esc():
    return [E(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0, unicode="", scancode=0)]


a = M.app("ODE showcase", size=(1360, 820))
sc = showcase.Showcase()
a.switch(sc)


def step(events=(), settle=0.35):
    a.frame(events=list(events), dt=0.016)
    time.sleep(settle)          # let the animations finish
    a.frame(events=[], dt=0.016)


def save(name):
    pygame.image.save(a.screen, os.path.join(OUT, name))
    print("saved", name)


tabs = [w for w in sc.root.walk() if isinstance(w, M.tabs)][0]
step()
save("showcase-dark.png")

bar = sc.root.items[0]
dd = [w for w in sc.root.walk() if isinstance(w, M.dropdown)][0]
step(click(dd.rect.center))
step([move((dd.rect.x + 60, dd.rect.bottom + 100))])
a.ode.overlays.close_popup()
step(click(bar._title_rects()[0].center))
step([move((70, 95))])
save("menus.png")
step(esc())

sc.ask_delete()
M.toast("Saved", "success")
M.toast("Something went wrong", "danger")
step()
save("dialog.png")
step(esc())
a.ode.overlays.toasts.clear()

M.ODE().set_theme("light")
step(click(tabs._tab_rects()[3].center))
save("showcase-light.png")

M.ODE().set_theme(os.path.join(ROOT, "themes", "ocean.json"))
step(click(tabs._tab_rects()[2].center))
step([move((1000, 160))], settle=0.8)
save("showcase-ocean.png")

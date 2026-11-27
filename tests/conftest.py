import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pygame  # noqa: E402
import pytest  # noqa: E402

import ODE as ode_module  # noqa: E402


@pytest.fixture
def ode():
    """A fresh ODE with a 1280x720 window for every test."""
    o = ode_module.ODE()
    o.set_theme("dark")
    o._overlays = None
    o._focus = None
    o.configure(size=(1280, 720), fullscreen=False, resizable=False)
    o.screen()
    yield o
    o._overlays = None
    o._focus = None


@pytest.fixture
def screen(ode):
    return ode.screen()


def ev(kind, **kw):
    return pygame.event.Event(kind, **kw)


def click(w_or_pos, button=1):
    pos = w_or_pos if isinstance(w_or_pos, tuple) else w_or_pos.rect.center
    return [ev(pygame.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(0, 0, 0)),
            ev(pygame.MOUSEBUTTONDOWN, pos=pos, button=button),
            ev(pygame.MOUSEBUTTONUP, pos=pos, button=button)]


def key(k, mod=0, text=""):
    return ev(pygame.KEYDOWN, key=k, mod=mod, unicode=text, scancode=0)


def typed(text):
    return ev(pygame.TEXTINPUT, text=text)

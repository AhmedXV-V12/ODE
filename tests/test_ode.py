import json
import os
import time

import pygame
import pytest

import ODE as M
from conftest import click, ev, key, typed


def run(w, events):
    out = []
    for e in events:
        r = w.handle_event(e)
        if r is not None:
            out.append(r)
    return out


def dispatch(ode, root, events):
    """What app.frame does: focus + overlays first, then the widgets."""
    for e in events:
        if not ode.handle_event(e):
            root.handle_event(e)


def finish_anims(monkeypatch):
    t = time.monotonic() + 5
    monkeypatch.setattr(M.time, "monotonic", lambda: t)


# ---------------------------------------------------------------- 1.0 API
def test_v1_api_is_kept(ode, screen):
    for name in ("ODE", "shapes", "text_field", "apps_mODE", "mouse", "Tools", "_ResourceManager"):
        assert hasattr(M, name)
    for attr in ("WHITE", "BLACK", "GRAY", "DARK_GRAY", "SCREEN_WIDTH", "SCREEN_HEIGHT",
                 "DIR", "FONT_PATH", "dexpy", "ifelx"):
        assert hasattr(ode, attr)
    assert ode.dexpy is pygame and ode.ifelx is os
    assert M.ODE() is ode
    for m in ("start", "screen", "release_screen", "restore_screen", "get_font", "clock",
              "get_resource_manager"):
        assert callable(getattr(ode, m))
    s = M.shapes()
    for m in ("text", "block_with_border_radius", "block", "circle", "rectangle", "button",
              "is_button_clicked", "wrap", "text_wrapped", "text_fit"):
        assert callable(getattr(s, m))
    r = s.button(screen, 10, 10, 200, 50, ode.GRAY, "Hi", 24, ode.BLACK)
    assert r == pygame.Rect(10, 10, 200, 50)
    assert s.is_button_clicked(r, ev(pygame.MOUSEBUTTONDOWN, pos=(20, 20), button=1))
    assert not s.is_button_clicked(r, ev(pygame.MOUSEBUTTONDOWN, pos=(500, 20), button=1))
    assert s.wrap("one two three four five six", 22, 90)[0] != "one two three four five six"
    h = s.text_wrapped(screen, "a b c d e f g h i j k", 22, ode.WHITE, 0, 0, 60)
    assert h > 30
    assert isinstance(M.Tools().get_current_time(), str)
    assert isinstance(M.apps_mODE().files_home(), list)
    m = M.mouse().mouse_obj(screen)
    m["handle_event"](ev(pygame.MOUSEMOTION, pos=(33, 44), rel=(0, 0), buttons=(0, 0, 0)))
    assert m["get_pos"]() == (33, 44)
    m["update"](screen)
    pygame.mouse.set_visible(True)


def test_text_field_behaviour_unchanged(ode, screen):
    f = M.text_field("Name", allowed="abc", lower=True, max_len=4)
    f.render(screen, 10, 10, 300)
    assert f.handle_event(ev(pygame.MOUSEBUTTONDOWN, pos=f.rect.center, button=1)) == "focus"
    f.focused = True
    f.handle_event(typed("AbXcab"))
    assert f.value == "abca"
    f.handle_event(key(pygame.K_BACKSPACE))
    assert f.value == "abc"
    assert f.handle_event(key(pygame.K_TAB)) == "next"
    assert f.handle_event(key(pygame.K_RETURN)) == "submit"


def test_release_and_restore_screen(ode):
    img = os.path.join(ode.DIR, "mouse", "m.png")
    ode.get_resource_manager().get_image(img)
    ode.release_screen()
    assert ode._screen is None
    assert not ode.get_resource_manager()._image_cache
    s = ode.restore_screen()
    assert s.get_size() == (1280, 720)


def test_fonts_found_and_bundled(ode):
    assert ode.FONT_PATH and ode.FONT_PATH.endswith("LiberationSans-Regular.ttf")
    assert os.path.dirname(ode.FONT_PATH) == os.path.join(ode.DIR, "fonts")
    assert ode.ARABIC_FONT_PATH.endswith("DejaVuSans.ttf")
    assert ode.MONO_FONT_PATH.endswith("LiberationMono-Regular.ttf")


def test_configure_window_and_fullscreen_default(ode):
    assert ode.screen().get_size() == (1280, 720)
    ode.configure(size=(800, 600))
    assert ode.screen().get_size() == (800, 600)
    assert ode.size() == (800, 600)
    ode.configure(title="Hello")
    assert pygame.display.get_caption()[0] == "Hello"
    # a new ODE object (not the shared one) starts fullscreen, as in 1.0
    fresh = object.__new__(M.ODE)
    fresh._initialized = False
    M.ODE.__init__(fresh)
    assert fresh._config["fullscreen"] is True and fresh._config["size"] is None


# ---------------------------------------------------------------- Arabic
def test_arabic_shaping_and_order():
    # "سلام": seen = initial, lam-alef final ligature, mim final
    shaped = M._shape("سلام")
    assert shaped == "ﺳﻼﻡ"
    vis = M.rtl("سلام")
    assert vis == "ﻡﻼﺳ"
    assert M.rtl("hello") == "hello"
    assert M.is_rtl("abc ب") and not M.is_rtl("abc")


def test_arabic_mixed_with_numbers_and_latin():
    vis = M.rtl("رقم 123")
    assert vis.startswith("123")
    vis = M.rtl("نظام ODE جديد")
    assert "ODE" in vis
    # the Latin word keeps its own order, the Arabic words swap places
    assert vis.index("ODE") > 0
    # brackets are mirrored inside right-to-left runs
    assert M.rtl("(ب)") == "(ﺏ)"


def test_arabic_harakat_stay_with_letter():
    vis = M.rtl("بَ")
    assert vis == "ﺏَ"


def test_arabic_letters_have_glyphs(ode):
    f = ode.get_resource_manager().get_font(24, ode.ARABIC_FONT_PATH)
    for ch in M.rtl("أهلا بكم في واجهة ODE الجديدة لإظهار النصوص"):
        if ch.strip():
            assert f.metrics(ch)[0] is not None, hex(ord(ch))


def test_render_text_uses_arabic_font(ode):
    _f, shown = ode.font_for("مرحبا", 20)
    assert shown == M.rtl("مرحبا")
    assert ode.render_text("مرحبا", 20, (255, 255, 255)).get_width() > 10


# ---------------------------------------------------------------- themes
def test_theme_builtin_and_json(ode, tmp_path):
    t = M.theme("light")
    assert t["bg"] == (244, 244, 246) and t["radius"] == 10  # radius comes from dark
    p = tmp_path / "mine.json"
    p.write_text(json.dumps({"extends": "light", "accent": [10, 20, 30]}))
    mine = M.theme(str(p))
    assert mine.accent == (10, 20, 30) and mine.bg == (244, 244, 246)
    out = tmp_path / "saved.json"
    mine.save(str(out))
    assert M.theme(str(out)) == mine
    ode.set_theme(str(p))
    assert ode.theme["accent"] == (10, 20, 30)
    with pytest.raises(ValueError):
        M.theme("no-such-theme")


def test_shipped_theme_files_load(ode):
    folder = os.path.join(ode.DIR, "themes")
    names = [n for n in os.listdir(folder) if n.endswith(".json")]
    assert len(names) >= 3
    for n in names:
        t = M.theme(os.path.join(folder, n))
        assert len(t["bg"]) == 3


# ---------------------------------------------------------------- animation
def test_anim_moves_to_target(monkeypatch):
    now = [100.0]
    monkeypatch.setattr(M.time, "monotonic", lambda: now[0])
    a = M.anim(0.0, duration=1.0)
    a.to(10)
    assert a.value == 0
    now[0] = 100.5
    assert 0 < a.value < 10
    now[0] = 101.5
    assert a.value == 10 and a.done


def test_mix():
    assert M.mix((0, 0, 0), (200, 100, 50), 0.5) == (100, 50, 25)


# ---------------------------------------------------------------- widgets
def test_button_click_and_keyboard(ode, screen):
    hits = []
    b = M.button("Go", on_click=lambda: hits.append(1), rect=(10, 10, 120, 44))
    assert "click" in run(b, click(b))
    b.focused = True
    assert run(b, [key(pygame.K_RETURN)]) == ["click"]
    assert run(b, [key(pygame.K_SPACE)]) == ["click"]
    # pressing then releasing outside is not a click
    run(b, [ev(pygame.MOUSEBUTTONDOWN, pos=b.rect.center, button=1),
            ev(pygame.MOUSEBUTTONUP, pos=(900, 900), button=1)])
    assert hits == [1, 1, 1]
    b.enabled = False
    assert run(b, click(b)) == []
    for kind in ("normal", "primary", "danger", "flat"):
        M.button("x", kind=kind, icon="check", rect=(0, 0, 100, 40)).draw(screen)


def test_checkbox_and_toggle(ode, screen):
    seen = []
    c = M.checkbox("Agree", on_change=seen.append, rect=(10, 10, 200, 36))
    run(c, click(c))
    assert c.checked and seen == [True]
    c.focused = True
    run(c, [key(pygame.K_SPACE)])
    assert not c.checked and seen == [True, False]
    t = M.toggle("Wi-Fi", True, rect=(10, 60, 200, 36))
    run(t, click(t))
    assert t.on is False
    c.draw(screen)
    t.draw(screen)


def test_slider(ode, screen):
    got = []
    s = M.slider(0, 100, 50, step=10, on_change=got.append, rect=(100, 100, 300, 36))
    tr = s._track()
    run(s, [ev(pygame.MOUSEBUTTONDOWN, pos=(tr.x, tr.centery), button=1)])
    assert s.value == 0
    run(s, [ev(pygame.MOUSEMOTION, pos=(tr.right, tr.centery), rel=(0, 0), buttons=(1, 0, 0)),
            ev(pygame.MOUSEBUTTONUP, pos=(tr.right, tr.centery), button=1)])
    assert s.value == 100 and isinstance(s.value, int)
    s.focused = True
    run(s, [key(pygame.K_LEFT), key(pygame.K_LEFT)])
    assert s.value == 80
    run(s, [key(pygame.K_HOME)])
    assert s.value == 0
    run(s, [ev(pygame.MOUSEMOTION, pos=s.rect.center, rel=(0, 0), buttons=(0, 0, 0)),
            ev(pygame.MOUSEWHEEL, x=0, y=1, flipped=False)])
    assert s.value == 10
    assert got[-1] == 10
    s.draw(screen)


def test_progress_bar(ode, screen, monkeypatch):
    p = M.progress_bar(0.2, rect=(0, 0, 300, 28), show_percent=True, text="Copy")
    p.value = 1.7
    assert p.value == 1.0
    p.draw(screen)
    M.progress_bar(indeterminate=True, rect=(0, 40, 300, 10)).draw(screen)


def test_radio_group(ode, screen):
    got = []
    r = M.radio_group(["a", "b", "c"], 0, on_change=lambda i, v: got.append(v), rect=(0, 0, 200, 108))
    run(r, click((20, 36 * 2 + 18)))
    assert r.selected == 2 and r.value == "c"
    r.focused = True
    run(r, [key(pygame.K_UP)])
    assert r.value == "b" and got == ["c", "b"]
    r.draw(screen)


def test_dropdown_popup(ode, screen):
    got = []
    d = M.dropdown(["red", "green", "blue"], 0, on_change=lambda i, v: got.append(v),
                   rect=(100, 100, 220, 44))
    dispatch(ode, d, click(d))
    assert d.open and ode.overlays.popup is not None
    pop = ode.overlays.popup
    row2 = (pop.rect.x + 20, pop.rect.y + 4 + 2 * pop.row_h + 10)
    dispatch(ode, d, [ev(pygame.MOUSEMOTION, pos=row2, rel=(0, 0), buttons=(0, 0, 0)),
                      ev(pygame.MOUSEBUTTONUP, pos=row2, button=1)])
    assert d.value == "blue" and not d.open and ode.overlays.popup is None
    # keyboard: open, move, choose
    d.focused = True
    dispatch(ode, d, [key(pygame.K_RETURN), key(pygame.K_UP), key(pygame.K_RETURN)])
    assert d.value == "green"
    # closed: up/down change directly
    dispatch(ode, d, [key(pygame.K_UP)])
    assert d.value == "red" and got == ["blue", "green", "red"]
    # Escape and a click outside close it
    dispatch(ode, d, [key(pygame.K_SPACE), key(pygame.K_ESCAPE)])
    assert ode.overlays.popup is None
    dispatch(ode, d, click(d) + [ev(pygame.MOUSEBUTTONDOWN, pos=(1000, 600), button=1)])
    assert ode.overlays.popup is None and not d.open
    d.draw(screen)


def test_text_area_editing(ode, screen):
    changes = []
    t = M.text_area("", on_change=changes.append, rect=(0, 0, 400, 200))
    t.focused = True
    run(t, [typed("hello"), key(pygame.K_RETURN), typed("world")])
    assert t.text == "hello\nworld"
    run(t, [key(pygame.K_UP), key(pygame.K_END), key(pygame.K_BACKSPACE)])
    assert t.text == "hell\nworld"
    run(t, [key(pygame.K_HOME, pygame.KMOD_CTRL), key(pygame.K_RIGHT, pygame.KMOD_SHIFT),
            key(pygame.K_RIGHT, pygame.KMOD_SHIFT)])
    assert t.selected_text() == "he"
    run(t, [key(pygame.K_c, pygame.KMOD_CTRL)])
    assert M.clipboard_get() == "he"
    run(t, [key(pygame.K_END, pygame.KMOD_CTRL), key(pygame.K_v, pygame.KMOD_CTRL)])
    assert t.text == "hell\nworldhe"
    run(t, [key(pygame.K_z, pygame.KMOD_CTRL)])
    assert t.text == "hell\nworld"
    run(t, [key(pygame.K_y, pygame.KMOD_CTRL)])
    assert t.text == "hell\nworldhe"
    run(t, [key(pygame.K_a, pygame.KMOD_CTRL), key(pygame.K_x, pygame.KMOD_CTRL)])
    assert t.text == "" and M.clipboard_get() == "hell\nworldhe"
    run(t, [typed("ab"), key(pygame.K_LEFT), key(pygame.K_DELETE)])
    assert t.text == "a"
    assert changes[-1] == "a"
    t.text = "\n".join("line %d" % i for i in range(50))
    run(t, [key(pygame.K_END, pygame.KMOD_CTRL)])
    assert t.scroll_y > 0
    t.draw(screen)


def test_text_area_mouse_and_read_only(ode, screen):
    t = M.text_area("abc\ndef", rect=(0, 0, 400, 200), read_only=True)
    inner = t._inner()
    lh = t._line_h()
    run(t, [ev(pygame.MOUSEBUTTONDOWN, pos=(inner.x + 1, inner.y + lh + 2), button=1)])
    assert t.cursor == (1, 0)
    run(t, [ev(pygame.MOUSEMOTION, pos=(inner.right - 2, inner.y + lh + 2), rel=(0, 0), buttons=(1, 0, 0)),
            ev(pygame.MOUSEBUTTONUP, pos=(inner.right - 2, inner.y + lh + 2), button=1)])
    assert t.selected_text() == "def"
    t.focused = True
    run(t, [typed("x")])
    assert t.text == "abc\ndef"


def test_text_area_click_then_type(ode):
    """A click (no drag) must not leave a selection behind: before 2.0.1 the
    second typed letter replaced the first ("My" -> "y")."""
    t = M.text_area("", rect=(0, 0, 400, 200))
    t.focused = True
    p = (t._inner().x + 40, t._inner().y + 10)
    run(t, [ev(pygame.MOUSEBUTTONDOWN, pos=p, button=1), ev(pygame.MOUSEBUTTONUP, pos=p, button=1)])
    assert t.selection() is None
    run(t, [typed("My first")])
    assert t.text == "My first"
    assert t.selection() is None
    # the same after a click inside existing text, and with Backspace / Delete
    t.text = "abcdef"
    p = (t._inner().x + t._measure("abc"), t._inner().y + 10)
    run(t, [ev(pygame.MOUSEBUTTONDOWN, pos=p, button=1), ev(pygame.MOUSEBUTTONUP, pos=p, button=1)])
    assert t.cursor == (0, 3)
    run(t, [key(pygame.K_BACKSPACE), typed("X"), typed("Y")])
    assert t.text == "abXYdef" and t.selection() is None
    run(t, [key(pygame.K_DELETE), typed("Z")])
    assert t.text == "abXYZef" and t.selection() is None


def test_text_area_tab_and_max_len(ode):
    t = M.text_area("", rect=(0, 0, 300, 100), tab_inserts=True, max_len=6)
    t.focused = True
    run(t, [key(pygame.K_TAB), typed("abcdef")])
    assert t.text == "    ab"


def test_label_wrap_and_rtl(ode, screen):
    l = M.label("one two three four five six seven", wrap=True)
    l.layout(pygame.Rect(0, 0, 120, 200))
    assert l.pref_size()[1] > l.ode.text_size("one", 22)[1] * 2
    M.label("مرحبا", rect=(0, 0, 300, 30)).draw(screen)


def test_icons_and_image(ode, screen, tmp_path):
    for n in M.icons.NAMES:
        M.icons.draw(screen, n, (0, 0, 24, 24), (255, 255, 255))
    surf = pygame.Surface((200, 100))
    surf.fill((255, 0, 0))
    p = tmp_path / "red.png"
    pygame.image.save(surf, str(p))
    for fit in ("contain", "cover", "stretch", "none"):
        im = M.image(str(p), fit=fit, radius=8, rect=(0, 0, 100, 100))
        im.draw(screen)
    im = M.image(str(p), fit="contain", rect=(0, 0, 100, 100))
    assert im._scaled(im._image()).get_size() == (100, 50)
    im = M.image(str(p), fit="cover", rect=(0, 0, 100, 100))
    assert im._scaled(im._image()).get_size() == (100, 100)
    M.image("missing.png", rect=(0, 0, 50, 50)).draw(screen)
    M.icon("home").draw(screen)


# ---------------------------------------------------------------- layout
def test_column_row_weights(ode):
    a, b, c = M.button("a"), M.spacer(), M.button("c")
    col = M.column([a, b, c], spacing=10, padding=5)
    col.layout(pygame.Rect(0, 0, 300, 500))
    assert a.rect.topleft == (5, 5) and a.rect.w == 290
    assert c.rect.bottom == 495
    r = M.row([M.button("x"), M.button("y", weight=1)], spacing=0)
    r.layout(pygame.Rect(0, 0, 600, 44))
    assert r.items[1].rect.right == 600
    rr = M.row([M.button("1"), M.button("2")], rtl=True, spacing=0)
    rr.layout(pygame.Rect(0, 0, 600, 44))
    assert rr.items[0].rect.x > rr.items[1].rect.x


def test_column_align_and_grid_and_center(ode):
    b = M.button("b")
    col = M.column([b], align="center")
    col.layout(pygame.Rect(0, 0, 500, 100))
    assert b.rect.centerx == 250 and b.rect.w < 500
    g = M.grid([M.button(str(i)) for i in range(5)], cols=2, spacing=0)
    g.layout(pygame.Rect(0, 0, 400, 400))
    assert g.items[1].rect.x == 200 and g.items[2].rect.y == 44 and g.items[4].rect.y == 88
    inner = M.button("x")
    c = M.center(inner, max_width=200, fill_width=True)
    c.layout(pygame.Rect(0, 0, 1000, 600))
    assert inner.rect.w == 200 and inner.rect.center == (500, 300)


def test_panel_and_resize_relayout(ode, screen):
    p = M.panel([M.label("x")], title="Title")
    p.layout(pygame.Rect(0, 0, 400, 300))
    assert p.items[0].rect.y > 16
    p.draw(screen)
    col = M.column([M.button("a", weight=1)])
    col.layout(pygame.Rect(0, 0, 800, 600))
    col.layout(pygame.Rect(0, 0, 400, 300))
    assert col.items[0].rect.size == (400, 300)


def test_scroll_panel(ode, screen):
    rows = [M.button("row %d" % i) for i in range(30)]
    sp = M.scroll_panel(M.column(rows, spacing=0), rect=(0, 0, 300, 200))
    sp.layout(sp.rect)
    assert sp.max_scroll() > 0
    run(sp, [ev(pygame.MOUSEMOTION, pos=(50, 50), rel=(0, 0), buttons=(0, 0, 0)),
             ev(pygame.MOUSEWHEEL, x=0, y=-2, flipped=False)])
    assert sp.scroll == 120
    sp.scroll_to(10000, smooth=False)
    assert sp.scroll == sp.max_scroll()
    sp.layout(sp.rect)
    # a click outside the visible part does not reach hidden rows
    hits = []
    rows[0].on_click = lambda: hits.append(0)
    run(sp, click((50, 250)))
    assert hits == []
    sp.draw(screen)


def test_scroll_panel_keeps_focus_visible(ode):
    rows = [M.button("row %d" % i) for i in range(30)]
    root = M.scroll_panel(M.column(rows, spacing=0), rect=(0, 0, 300, 200))
    root.layout(root.rect)
    ode.focus.root = root
    for _ in range(20):
        ode.focus.handle_event(key(pygame.K_TAB))
    root.update(0.016)
    assert ode.focus.current is rows[19]
    assert root.scroll > 0


def test_scroll_list(ode, screen):
    picked, opened = [], []
    l = M.scroll_list(["item %d" % i for i in range(20)], on_select=lambda i, it: picked.append(i),
                      on_activate=lambda i, it: opened.append(it), rect=(0, 0, 300, 200))
    run(l, click((50, 60)))
    assert l.selected == 1
    run(l, click((50, 60)))
    assert opened == ["item 1"]
    l.focused = True
    run(l, [key(pygame.K_END)])
    assert l.selected == 19 and l.scroll == l._max()
    run(l, [key(pygame.K_HOME), key(pygame.K_DOWN), key(pygame.K_RETURN)])
    assert l.selected == 1 and opened[-1] == "item 1"
    l.set_items([("folder", "Docs", "/docs"), ("file", "a.txt", "/a.txt")])
    l.select(1)
    assert l.value() == "/a.txt"
    l.draw(screen)


def test_tabs(ode, screen):
    p1, p2 = M.label("one"), M.label("two")
    t = M.tabs([("One", p1), ("Two", p2)], rect=(0, 0, 500, 300))
    t.layout(t.rect)
    assert t.children() == [p1]
    r2 = t._tab_rects()[1]
    run(t, click(r2.center))
    assert t.selected == 1 and t.children() == [p2]
    assert p2.rect.y == t.bar_height + 8
    t.focused = True
    run(t, [key(pygame.K_LEFT)])
    assert t.selected == 0
    t.draw(screen)


def test_menu_bar_and_context_menu(ode, screen):
    done = []
    bar = M.menu_bar([("File", [("Open", lambda: done.append("open"), "Ctrl+O"), None,
                                ("Quit", lambda: done.append("quit"))]),
                      ("Help", [("About", lambda: done.append("about"))])], rect=(0, 0, 800, 38))
    dispatch(ode, bar, click(bar._title_rects()[0].center))
    pop = ode.overlays.popup
    assert pop is not None and bar.open_index == 0
    # move onto "Help" while open switches menus
    dispatch(ode, bar, [ev(pygame.MOUSEMOTION, pos=bar._title_rects()[1].center, rel=(0, 0), buttons=(0, 0, 0))])
    assert bar.open_index == 1
    dispatch(ode, bar, [key(pygame.K_DOWN), key(pygame.K_RETURN)])
    assert done == ["about"] and ode.overlays.popup is None and bar.open_index == -1
    dispatch(ode, bar, click(bar._title_rects()[0].center))
    rows = ode.overlays.popup._rows()
    quit_row = [r for i, it, r in rows if it and it[0] == "Quit"][0]
    dispatch(ode, bar, click(quit_row.center))
    assert done == ["about", "quit"]
    bar.draw(screen)
    # right click menu on any widget
    w = M.button("x", rect=(300, 300, 100, 40), context_menu=[("Hi", lambda: done.append("hi"))])
    dispatch(ode, w, [ev(pygame.MOUSEBUTTONDOWN, pos=(310, 310), button=3)])
    assert ode.overlays.popup is not None
    dispatch(ode, w, [key(pygame.K_DOWN), key(pygame.K_RETURN)])
    assert done[-1] == "hi"


# ---------------------------------------------------------------- windows
def test_window_drag_raise_close(ode, screen):
    closed = []
    base = M.button("under", rect=(0, 0, 1280, 720))
    hits = []
    base.on_click = lambda: hits.append(1)
    w = M.window("Win", M.label("hi"), rect=(100, 100, 300, 200), on_close=closed.append).open()
    w2 = M.window("Win2", None, rect=(150, 150, 300, 200)).open()
    assert ode.overlays.windows == [w, w2]
    dispatch(ode, base, click((110, 290)))   # inside w only -> raised, not the button
    assert ode.overlays.windows[-1] is w and hits == []
    dispatch(ode, base, [ev(pygame.MOUSEBUTTONDOWN, pos=(120, 110), button=1),
                         ev(pygame.MOUSEMOTION, pos=(220, 160), rel=(0, 0), buttons=(1, 0, 0)),
                         ev(pygame.MOUSEBUTTONUP, pos=(220, 160), button=1)])
    assert w.rect.topleft == (200, 150)
    dispatch(ode, base, click(w._close_rect().center))
    assert not w.is_open and closed == [None]
    dispatch(ode, base, click((1000, 650)))
    assert hits == [1]
    ode.overlays.draw(screen)


def test_dialog_modal_blocks_and_returns(ode, screen):
    res = []
    hits = []
    base = M.button("under", rect=(0, 0, 1280, 720), on_click=lambda: hits.append(1))
    ode.focus.root = base
    d = M.dialog("Q", "Sure?", ("Yes", "No"), on_result=res.append).open()
    assert ode.overlays.modals == [d]
    assert ode.focus.current is d.buttons[0]
    dispatch(ode, base, click((5, 5)))
    assert hits == [] and d.is_open
    dispatch(ode, base, [key(pygame.K_TAB)])
    assert ode.focus.current is d.buttons[1]
    dispatch(ode, base, [key(pygame.K_RETURN)])
    assert res == ["No"] and not d.is_open and ode.overlays.modals == []
    M.confirm("t", "x", on_result=res.append)
    dispatch(ode, base, [key(pygame.K_RETURN)])
    assert res[-1] is True
    M.message_box("t", "x", on_result=res.append)
    dispatch(ode, base, [key(pygame.K_ESCAPE)])
    assert res[-1] is None
    ode.overlays.draw(screen)


def test_toasts_and_tooltip(ode, screen, monkeypatch):
    M.toast("hello", "success", seconds=1)
    assert len(ode.overlays.toasts) == 1
    ode.overlays.draw(screen)
    b = M.button("b", rect=(10, 10, 100, 40), tooltip="tip text")
    dispatch(ode, b, [ev(pygame.MOUSEMOTION, pos=(20, 20), rel=(0, 0), buttons=(0, 0, 0))])
    assert ode.overlays._hint is b
    finish_anims(monkeypatch)
    ode.overlays.update(0.1)
    assert ode.overlays.toasts == []
    before = screen.copy()
    ode.overlays.draw(screen)
    assert screen.get_at((40, 50)) != before.get_at((40, 50))


# ---------------------------------------------------------------- focus
def test_focus_tab_order_and_click(ode):
    a, b, c = M.button("a"), M.checkbox("b"), M.text_field("c")
    lab = M.label("not focusable")
    col = M.column([a, lab, b, c])
    col.layout(pygame.Rect(0, 0, 400, 400))
    ode.focus.root = col
    f = ode.focus
    f.handle_event(key(pygame.K_TAB))
    assert f.current is a and a.focused and f.keyboard
    f.handle_event(key(pygame.K_TAB))
    f.handle_event(key(pygame.K_TAB))
    assert f.current is c and c.focused
    f.handle_event(key(pygame.K_TAB, pygame.KMOD_SHIFT))
    assert f.current is b and not c.focused
    f.handle_event(ev(pygame.MOUSEBUTTONDOWN, pos=a.rect.center, button=1))
    assert f.current is a and not f.keyboard
    f.handle_event(ev(pygame.MOUSEBUTTONDOWN, pos=lab.rect.center, button=1))
    assert f.current is None
    b.enabled = False
    f.handle_event(key(pygame.K_TAB))
    f.handle_event(key(pygame.K_TAB))
    assert f.current is c


def test_text_field_typing_via_focus(ode):
    tf = M.text_field("name")
    col = M.column([tf])
    col.layout(pygame.Rect(0, 0, 400, 200))
    ode.focus.root = col
    dispatch(ode, col, click(tf) + [typed("abc")])
    assert tf.value == "abc"


# ---------------------------------------------------------------- file picker
def test_file_picker(ode, screen, tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "b.png").write_text("x")
    (tmp_path / ".hidden").write_text("x")
    got = []
    fp = M.file_picker(on_pick=got.append, start_dir=str(tmp_path), extensions=[".txt"]).open()
    names = [it[1] for it in fp.listing.items]
    assert names == ["sub", "a.txt"]
    fp.listing.select(1)
    fp._ok()
    assert got == [str(tmp_path / "a.txt")] and not fp.is_open
    fp = M.file_picker(on_pick=got.append, start_dir=str(tmp_path)).open()
    fp.listing.select(0)
    fp.listing.activate()
    assert fp.path == str(tmp_path / "sub")
    fp.go_up()
    assert fp.path == str(tmp_path)
    fp.layout()
    ode.overlays.draw(screen)
    dispatch(ode, M.label(""), [key(pygame.K_ESCAPE)])
    assert got[-1] is None and not fp.is_open
    fp = M.file_picker(on_pick=got.append, start_dir=str(tmp_path), pick_folder=True).open()
    assert [it[1] for it in fp.listing.items] == ["sub"]
    fp._ok()
    assert got[-1] == str(tmp_path)


# ---------------------------------------------------------------- app
def test_app_scenes(ode):
    log = []

    class A(M.scene):
        def on_enter(self, **data):
            log.append(("enter A", data))
            self.b = M.button("go", on_click=lambda: self.app.switch("b", x=1))
            self.root = M.column([self.b], padding=20)

        def on_exit(self):
            log.append("exit A")

    class B(M.scene):
        def on_enter(self, **data):
            log.append(("enter B", data))
            self.root = M.label("B")

    a = M.app("t", size=(640, 480))
    a.add("a", A())
    a.add("b", B())
    a.switch("a")
    a.frame(events=[], dt=0.016)
    sa = a.current
    a.frame(events=click(sa.b), dt=0.016)
    assert isinstance(a.current, B)
    assert log == [("enter A", {}), "exit A", ("enter B", {"x": 1})]
    a.push(A())
    a.pop()
    assert isinstance(a.current, B)
    a.frame(events=[ev(pygame.QUIT)], dt=0.016)
    assert not a.running
    assert a.screen.get_size() == (640, 480)


def test_showcase_example_runs(ode, monkeypatch):
    import importlib.util
    spec = importlib.util.spec_from_file_location("showcase", os.path.join(ode.DIR, "examples", "showcase.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    a = M.app("t", size=(1360, 820))
    a.switch(mod.Showcase())
    for _ in range(3):
        a.frame(events=[], dt=0.016)
    # walk every focusable widget with Tab and press Space on none of the dialogs
    for _ in range(40):
        a.frame(events=[key(pygame.K_TAB)], dt=0.016)
    assert ode.focus.current is not None

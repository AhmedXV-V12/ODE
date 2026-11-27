# ODE guide

Everything in `ODE.py`, with short examples. All names are imported with
`from ODE import ...`.

- [1. Two ways to use ODE](#1-two-ways-to-use-ode)
- [2. The screen](#2-the-screen)
- [3. Widgets in general](#3-widgets-in-general)
- [4. Input widgets](#4-input-widgets)
- [5. Layout](#5-layout)
- [6. Scrolling, tabs, menus](#6-scrolling-tabs-menus)
- [7. Windows, dialogs, toasts, tooltips](#7-windows-dialogs-toasts-tooltips)
- [8. Themes and animation](#8-themes-and-animation)
- [9. Arabic text and fonts](#9-arabic-text-and-fonts)
- [10. Keyboard focus](#10-keyboard-focus)
- [11. Images, icons, file picker](#11-images-icons-file-picker)
- [12. The 1.0 API](#12-the-10-api)

## 1. Two ways to use ODE

**With `app` and `scene`.** ODE runs the loop for you: events, focus,
popups, dialogs, drawing and the frame rate.

```python
from ODE import app, scene, column, button

class Home(scene):
    def on_enter(self, **data):
        self.root = column([button("Settings", on_click=lambda: self.app.switch("settings"))],
                           padding=20)

class Settings(scene):
    def on_enter(self, **data):
        self.root = column([button("Back", on_click=lambda: self.app.switch("home"))], padding=20)

a = app("My program", size=(1280, 720))      # fullscreen=True for the whole screen
a.add("home", Home())
a.add("settings", Settings())
a.run("home")
```

`app(title, size, fullscreen=False, fps=60, theme=None, resizable=True,
cursor=False, quit_on_escape=False, icon=None)`

- `switch(name_or_scene, **data)` replaces the scene and passes `data` to
  `on_enter`.
- `push(scene)` / `pop()` open a scene on top and come back.
- `quit()` ends `run()`.
- `frame(events=None, dt=None)` runs one frame, which tests can use.
- `cursor=True` draws ODE's own pointer (`mouse/m.png`).

A `scene` has `root` (one widget, usually a `column`), `on_enter(**data)`,
`on_exit()`, and `handle_event`, `update(dt)`, `layout(rect)`, `draw(surface)`,
which you can override for full control.

**In your own loop.** This is how ODE installer uses it (see
`examples/classic_loop.py`):

```python
ode = ODE()
screen = ode.screen()
form = column([...])
ode.focus.root = form                 # optional: Tab navigation
while running:
    for event in pygame.event.get():
        if ode.handle_event(event):   # focus, popups, windows, dialogs first
            continue
        form.handle_event(event)
    screen.fill(ode.theme["bg"])
    form.layout((40, 40, 400, 500))   # place it (every frame is fine)
    form.draw(screen)
    ode.draw_overlays(screen)         # windows, dialogs, popups, tooltips, toasts
    pygame.display.flip()
```

## 2. The screen

```python
ode = ODE()                       # one shared object (singleton)
ode.configure(size=(1280, 720))   # a normal window instead of fullscreen
ode.configure(fullscreen=True)    # back to fullscreen at the desktop size
ode.configure(resizable=True, title="My program", icon="icon.png")
screen = ode.screen()             # opens the display once
ode.size()                        # current (width, height)
ode.release_screen()              # close the window, e.g. while another program runs
ode.restore_screen()              # and open it again
```

The default is fullscreen at the desktop size, as in ODE installer. ODE
also turns off SDL's "minimise on focus loss", so a fullscreen window
does not vanish on window managers without a taskbar.

## 3. Widgets in general

Every 2.0 widget takes these keyword arguments:

| Argument | Meaning |
| --- | --- |
| `rect=(x, y, w, h)` | place it yourself. Leave it out inside a layout |
| `tooltip="..."` | text shown when the mouse rests on it |
| `weight=1` | in a row/column: share of the free space (0 = natural size) |
| `min_size=(w, h)` | natural size to use instead of the computed one |
| `enabled=False` | greyed out, ignores input |
| `visible=False` | not drawn, takes no space, gets no events |
| `context_menu=[("Copy", fn), None, ("Paste", fn)]` | right-click menu (`None` = separator) |

Methods: `handle_event(event)` returns a short result string (`"click"`,
`"changed"`, `"select"`...) or `None`. `draw(surface)`, `layout(rect)`,
`pref_size()`, `update(dt)`. Make your own widget by subclassing `widget`
and writing `default_size()`, `on_event(event)` and `paint(surface)`.

## 4. Input widgets

```python
label("Text", size=None, color=None, bold=False, align="auto", wrap=False, mono=False)
button("Save", on_click=fn, kind="normal" | "primary" | "danger" | "flat", icon="save")
checkbox("Remember me", checked=False, on_change=fn)        # fn(checked)
toggle("Wi-Fi", True, on_change=fn)                          # fn(on); .on
slider(0, 100, value=50, step=1, on_change=fn, fmt="%d%%")    # fn(value); arrows, wheel
progress_bar(0.4, text="Copying", show_percent=True)         # .value = 0..1, slides smoothly
progress_bar(indeterminate=True, height=10)                  # moving stripe
radio_group(["Small", "Large"], selected=0, on_change=fn, horizontal=True)   # fn(i, text)
dropdown(["Arabic", "English"], selected=0, on_change=fn)    # fn(i, text); .value
text_field("Password", masked=True, max_len=63, allowed=None, lower=False)  # one line
text_area("text", on_change=fn, read_only=False, mono=False, tab_inserts=False, max_len=None)
```

`text_area` keys: typing, Enter, Backspace, Delete, arrows, Home/End
(Ctrl for the whole text), PageUp/PageDown, Shift to select, mouse drag
to select, Ctrl+A/C/X/V, Ctrl+Z/Ctrl+Y, mouse wheel. `text` reads or
sets the whole text, and `selected_text()` returns the selection.

The clipboard is SDL's (shared with other programs) when the system has
one, and a private one otherwise: `clipboard_get()`, `clipboard_put(text)`.

## 5. Layout

```python
column([a, b, c], padding=16, spacing=10, align="stretch")   # top to bottom
row([a, spacer(), b], spacing=10, align="center", rtl=False)  # left to right
grid([...], cols=3, row_height=None)                          # equal columns
panel([...], title="Settings")                                # column with a box behind it
center(child, max_width=480, fill_width=True)                 # middle of the screen
spacer(size=0, weight=1)                                      # empty space that pushes
```

Children with `weight=0` get their natural size; the free space is shared
by the children with `weight > 0`. `align` places children across the
line: `stretch`, `start`, `center` or `end`. `rtl=True` lays a row out
right to left for Arabic screens.

Layouts are computed from the size they are given, so a scene laid out
for a 1280x720 window also fits a 1920x1080 fullscreen. Containers have
`add(w)`, `remove(w)` and `clear()`.

## 6. Scrolling, tabs, menus

```python
scroll_panel(column([...]))     # wheel, drag the bar; keeps the Tab focus in view
scroll_list(["a", "b"], on_select=fn, on_activate=fn, row_height=40)
scroll_list([("folder", "Documents", "/home/me/Documents")])   # (icon, text, value)
tabs([("General", page1), ("Advanced", page2)], on_change=fn)
menu_bar([("File", [("Open", fn, "Ctrl+O"), None, ("Quit", fn)])])
```

A `scroll_list` item is a string, a `(text, value)` pair or an
`(icon, text, value)` triple. `on_select(i, item)` runs on click and arrow
keys, `on_activate(i, item)` on double click and Enter. `value()` returns
the selected value and `set_items(items)` replaces the list.

Menu items are `(text, callback, shortcut_text, enabled)`; only the text
and the callback are required. `None` is a separator. While a menu is
open, moving to another title or pressing Left/Right switches menus.

## 7. Windows, dialogs, toasts, tooltips

```python
w = window("Tools", column([...]), rect=(200, 120, 420, 300), on_close=fn).open()
w.close()

dialog("Delete?", "This can't be undone.", ("Delete", "Cancel"),
       on_result=lambda button_text: ..., kinds={"Delete": "danger"}).open()
message_box("Done", "All files were copied.")
confirm("Quit?", "Unsaved work will be lost.", on_result=lambda yes: ..., danger=True)
toast("Saved", "success", seconds=3)       # info | success | warning | danger
button("?", tooltip="Shows the help page")
```

- Windows are dragged by the title bar; a click raises a window over the
  others.
- Dialogs are modal: the rest of the screen is dimmed and gets no input
  until the dialog is answered. Enter presses the default button and
  Escape returns `None`.
- All of these live in `ODE().overlays`, which `app` draws for you. In
  your own loop, call `ode.handle_event(event)` and
  `ode.draw_overlays(screen)`.

## 8. Themes and animation

```python
ODE().set_theme("light")                    # dark (default) | light
ODE().set_theme("themes/ocean.json")        # a JSON file
ODE().set_theme("dark", accent=(0, 160, 255), radius=4)    # a theme with changes
t = ODE().theme; t["accent"]; t.accent      # read a value
```

A JSON theme can start from another with `"extends": "dark"` and change
only some keys:

```json
{ "extends": "dark", "name": "mine", "accent": [64, 170, 255], "radius": 14 }
```

| Key | Used for |
| --- | --- |
| `bg` | screen background |
| `surface`, `surface_hover`, `surface_pressed`, `surface_alt` | boxes, hovered/pressed boxes, tracks and title bars |
| `border`, `border_focus` | outlines, focused outline |
| `text`, `text_muted`, `text_disabled` | text colours |
| `accent`, `accent_hover`, `accent_text` | primary buttons, selection, ticks, sliders, and the text on them |
| `selection` | selected text in `text_area` |
| `success`, `warning`, `danger`, `info` | toasts, danger buttons |
| `shadow`, `dim` | shadows, the dimming behind dialogs (`[r, g, b, alpha]`) |
| `tooltip_bg`, `tooltip_text` | tooltips |
| `radius`, `small_radius` | corner rounding |
| `font_size`, `small_font_size`, `padding`, `spacing` | sizes |
| `anim_speed` | seconds for hover/press/focus animation (0 turns animation off) |

`theme(...).save("my.json")` writes a theme out. The shipped themes are
in `themes/`.

Animation: `anim(value, duration=None)` is a number that slides to a new
target. It is time-based and needs no update call:

```python
a = anim(0.0, duration=0.3)
a.to(1.0)
x = 100 + 200 * a.value      # read it while drawing
mix(color_a, color_b, a.value)
```

## 9. Arabic text and fonts

Every widget, `shapes.text` and `ODE().render_text` shape Arabic letters
(joined forms, lam-alef) and put the line in right-to-left order, with
Latin words and numbers kept in their own order. You can also call it
yourself: `rtl(text)` returns the string ready to draw, and `is_rtl(text)`
tells whether a string has Arabic. Labels with `align="auto"` (the
default) put Arabic lines on the right.

Fonts are searched in this order: the `fonts/` folder next to `ODE.py`,
then the usual Linux, Windows and macOS places, then pygame's own font.

| Attribute | Default |
| --- | --- |
| `FONT_PATH` | Liberation Sans Regular (same metrics as Arial) |
| `BOLD_FONT_PATH` | Liberation Sans Bold |
| `MONO_FONT_PATH` | Liberation Mono |
| `ARABIC_FONT_PATH`, `ARABIC_BOLD_FONT_PATH` | DejaVu Sans, used for any text that contains Arabic |

You can change them on `ODE()` before drawing, e.g.
`ODE().ARABIC_FONT_PATH = "fonts/MyArabic.ttf"`.

Text editing inside `text_area` and `text_field` works on the stored
text. Arabic is displayed shaped, but the cursor position is measured
left to right.

## 10. Keyboard focus

`ODE().focus` moves the focus across every focusable widget of the scene
(and the open windows) with Tab and Shift+Tab. A click focuses what was
clicked. While a dialog is open, only its widgets can get the focus.

| Widget | Keys when focused |
| --- | --- |
| button | Enter, Space |
| checkbox / toggle | Space, Enter |
| slider | arrows, Home, End |
| radio_group | arrows |
| dropdown | Up/Down change, Enter/Space open; in the list: arrows, Enter, Escape |
| scroll_list | arrows, PageUp/PageDown, Home/End, Enter |
| tabs | Left/Right |
| text_field / text_area | typing |

The focus ring only shows after the keyboard was used (`focus.keyboard`),
so mouse users see no rings. `focus.set(widget)` focuses a widget from
code, and `focus.next()` moves to the next one.

## 11. Images, icons, file picker

```python
image("photo.png", fit="contain" | "cover" | "stretch" | "none", radius=12)
icon("folder", size=24)
icons.draw(surface, "check", (x, y, 24, 24), color)       # icons.NAMES lists them all
file_picker(on_pick=lambda path: ..., start_dir="~", extensions=[".png", ".jpg"]).open()
file_picker(on_pick=fn, pick_folder=True).open()
```

`on_pick` gets the full path, or `None` when cancelled. On Windows,
"Up" from a drive root lists the drives.

## 12. The 1.0 API

These work exactly as in ODE installer:

- `ODE()`: the colour names (`WHITE`, `BLACK`, `GRAY`, `DARK_GRAY`...),
  `SCREEN_WIDTH`/`SCREEN_HEIGHT`, `DIR`, `FONT_PATH`, `dexpy` (pygame),
  `ifelx` (os), `start()`, `screen()`, `release_screen()`, `restore_screen()`,
  `get_font()`, `clock()`, `get_resource_manager()`.
- `shapes()`: `text`, `block_with_border_radius`, `block`, `circle`,
  `rectangle`, `button`, `is_button_clicked`, `wrap`, `text_wrapped`,
  `text_fit`.
- `text_field(label, value, masked, max_len, allowed, lower)` with
  `render(surface, x, y, width)` and `handle_event(event)`, which returns
  `"focus"`, `"next"` or `"submit"`.
- `apps_mODE().files_home()`, `mouse().mouse_obj(screen)`,
  `Tools().get_current_time()`, `Tools().terminal(screen)`.

These 1.0 objects also gained things in 2.0:

- `shapes`: `border`, `line`, `shadow`, `gradient`, `icon`, `alpha_rect`,
  and `align` in `text` (0 = left, 1 = centre, 2 = right).
- `text_field`: Ctrl+V and layout and focus support.
- `apps_mODE.list_dir()` and `Tools.get_current_date()`.
- `mouse`: falls back to a drawn arrow when `mouse/m.png` is missing.
- All 1.0 drawing also handles Arabic text now.

<p align="center"><img src="docs/logo.png" alt="ODE" width="220"></p>

# ODE

ODE is a ready-made UI layer that sits on top of pygame. It is one Python
file (`ODE.py`) with one dependency (pygame): import it and you get
buttons, text fields, lists, windows, dialogs, menus, themes, animation,
Arabic text and keyboard navigation, without drawing them yourself.

ODE first shipped inside [ODE installer](https://github.com/AhmedXV-V12/ODE-installer),
where it draws the whole installer screen. This repository is ODE on its
own, as a library anyone can use and grow.

![ODE showcase, dark theme](docs/screenshots/showcase-dark.png)

## What you get

| Area | What is in ODE.py |
| --- | --- |
| Inputs | `button`, `checkbox`, `toggle`, `slider`, `progress_bar`, `radio_group`, `dropdown`, `text_field`, `text_area` (multi-line, selection, copy/paste, undo) |
| Layout | `column`, `row`, `grid`, `panel`, `center`, `spacer`. Sizes follow the screen, so one layout works at any resolution |
| Containers | `scroll_panel`, `scroll_list`, `tabs`, `menu_bar`, right-click `context_menu` on any widget |
| Windows | draggable `window`, modal `dialog`, `message_box`, `confirm`, `file_picker` |
| Look | `theme` (dark, light, or your own JSON file), hover, press and focus animation, `tooltip`, `toast` notifications, built-in `icons`, `image` |
| Text | Arabic letters joined and drawn right to left, with no extra packages. Bundled free fonts (Liberation Sans, DejaVu Sans) |
| Program | `app` (main loop), `scene` (one screen of your program), `focus_manager` (Tab / Shift+Tab across every widget) |
| Screen | fullscreen at desktop size (the default, as in ODE installer) or a normal, resizable window |

Everything from ODE 1.0 (`ODE`, `shapes`, `text_field`, `apps_mODE`,
`mouse`, `Tools`) is still there and works the same way, so old programs
keep running.

## Install

```sh
pip install pygame
git clone https://github.com/AhmedXV-V12/ODE.git
```

Put `ODE.py` and the `fonts/`, `mouse/` and `themes/` folders next to your
program, or add the ODE folder to `sys.path`.

## A first program

```python
from ODE import app, scene, column, center, label, button, text_field, toast

class Hello(scene):
    def on_enter(self, **data):
        self.name = text_field("What is your name?")
        self.root = center(column([
            label("Hello from ODE", size=34, bold=True),
            self.name,
            button("Say hello", kind="primary", on_click=self.greet),
        ], spacing=16), max_width=480, fill_width=True)

    def greet(self):
        toast("Hello, %s!" % (self.name.value or "world"), "success")

app("Hello ODE", size=(900, 600)).run(Hello())
```

Try the examples:

```sh
python examples/hello.py
python examples/showcase.py            # every widget
python examples/showcase.py --light    # light theme
python examples/classic_loop.py        # ODE in your own pygame loop
```

## Turn your program into a Linux ELF file

ODE programs are built the same way as ODE installer's window (`app.bin`):
[Nuitka](https://nuitka.net) compiles the Python code and packs Python,
pygame, ODE, the fonts and the themes into **one executable file**.

```sh
sudo apt install gcc patchelf python3-venv
python3 -m venv ~/ode-venv && . ~/ode-venv/bin/activate
pip install -r requirements-build.txt
bash tools/build-elf.sh examples/hello.py
./build/hello.bin
```

The step-by-step guide, including your own images and sounds, fullscreen
kiosk use and common problems, is in [docs/build-elf.md](docs/build-elf.md).

## Documentation

- [docs/guide.md](docs/guide.md): every widget, layout, theme key and event
- [docs/build-elf.md](docs/build-elf.md): building an ELF with Nuitka
- [CHANGELOG.md](CHANGELOG.md): what changed in each version

## Screenshots

| Light theme | Ocean theme (JSON) |
| --- | --- |
| ![light](docs/screenshots/showcase-light.png) | ![ocean](docs/screenshots/showcase-ocean.png) |
| Menus and dropdowns | Dialogs and toasts |
| ![menus](docs/screenshots/menus.png) | ![dialog](docs/screenshots/dialog.png) |

## Tests

```sh
pip install pytest
python -m pytest tests -q
```

The tests run without a screen (`SDL_VIDEODRIVER=dummy`). They click,
type and press keys on every widget and check the 1.0 API.

## License

ODE is free software under the **GNU Affero General Public License v3.0
or later** ([LICENSE](LICENSE)). You may use it, study it, change it and
share it. If you share a changed ODE, or run one for users over a
network, you have to share your changes under the same license, so ODE
stays open and keeps its name and history.

The bundled fonts keep their own free licenses: Liberation fonts under
the SIL Open Font License 1.1 (`fonts/LICENSE-Liberation.txt`) and
DejaVu fonts under the Bitstream Vera / DejaVu license
(`fonts/LICENSE-DejaVu.txt`).

Copyright (C) 2025-2026 AhmedXV-V12.

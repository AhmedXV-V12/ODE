# Building an ODE program into a Linux ELF file (Nuitka)

This is how the ODE installer window was shipped: the Python program was
compiled by [Nuitka](https://nuitka.net) into one native file, `app.bin`,
that runs on a Linux system with no Python installed. You can do the
same with any program built on ODE.

Nuitka turns your Python code into C, compiles it with gcc, and packs
Python itself, pygame (with its SDL libraries), `ODE.py` and ODE's data
folders (fonts, mouse pointer, themes) into a single executable.

Tested here: Ubuntu 24.04, Python 3.12, pygame 2.6.1, Nuitka 4.4. The
`examples/hello.py` build is a 12 MB ELF that needs only the system libc.
It runs from any folder, with `env -i` (no Python on the PATH), and on a
real X11/Wayland display.

## 1. What you need (once)

On the Linux machine where you build (Debian/Ubuntu commands shown):

```sh
sudo apt install python3 python3-venv python3-dev gcc patchelf ccache
python3 -m venv ~/ode-venv
. ~/ode-venv/bin/activate
pip install -r requirements-build.txt     # pygame, nuitka, zstandard, pytest
```

- `gcc` compiles the C code Nuitka writes.
- `patchelf` fixes library paths inside the bundle; Nuitka stops without it.
- `zstandard` compresses the single file (without it the file is much bigger).
- `ccache` is optional and makes the second build much faster.

## 2. Lay out your program

The simplest layout, the same one ODE installer used:

```
my_program/
  app.py          your program (imports ODE)
  ODE.py
  fonts/  mouse/  themes/      from this repository
  assets/         your own images, sounds... (optional)
```

Find your own files relative to the program, not the current folder.
This works both from source and from the built file:

```python
import os
HERE = os.path.dirname(os.path.abspath(__file__))
logo = os.path.join(HERE, "assets", "logo.png")
```

ODE does the same for its own files (`ODE().DIR`).

## 3. Build

With the script in this repository:

```sh
bash tools/build-elf.sh my_program/app.py            # -> build/app.bin
bash tools/build-elf.sh my_program/app.py myprog     # -> build/myprog.bin
EXTRA_DATA="assets sounds" bash tools/build-elf.sh my_program/app.py
```

Or run Nuitka yourself. This is exactly what the script runs:

```sh
python -m nuitka \
    --onefile \
    --assume-yes-for-downloads \
    --include-module=ODE \
    --include-data-dir=fonts=fonts \
    --include-data-dir=mouse=mouse \
    --include-data-dir=themes=themes \
    --include-data-dir=assets=assets \
    --output-dir=build \
    --output-filename=app.bin \
    --remove-output \
    app.py
```

What the options mean:

| Option | Why |
| --- | --- |
| `--onefile` | one executable file. Without it (`--standalone` only) you get a folder `app.dist/` that starts a bit faster |
| `--include-module=ODE` | make sure `ODE.py` is compiled in, even if it is imported in an unusual way |
| `--include-data-dir=SRC=DEST` | copy a folder into the bundle; it appears next to `ODE.py` at run time |
| `--output-filename` | the file name; Nuitka's default on Linux is `<script>.bin`, which is where `app.bin` came from |
| `--remove-output` | delete the temporary C build folder afterwards |

The first build takes a few minutes (about one minute for `hello.py` on
an 8-core PC); later builds with ccache are faster.

## 4. Run it

```sh
chmod +x build/app.bin
./build/app.bin
```

Copy the file to the target machine and run it. It needs:

- an x86-64 Linux with a glibc **as new or newer** than the one you
  built on. Build on the oldest system you want to support.
- a graphical session (X11 or Wayland). pygame's SDL talks to it directly.

To start it automatically in a kiosk session (as ODE installer does with
openbox), add it to the session's autostart, for example
`~/.config/openbox/autostart`:

```sh
/opt/myprog/app.bin &
```

Programs that open fullscreen should keep ODE's default
`SDL_VIDEO_MINIMIZE_ON_FOCUS_LOSS=0` (ODE sets it for you), so the window
does not disappear when a dialog from another program takes the focus.

## 5. Check the build without a screen

Every example accepts `--frames N`: it draws N frames and exits. With
SDL's dummy driver you can test a build on a server or in CI:

```sh
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy ./build/hello.bin --frames 5
# ODE 2.0.0 font: LiberationSans-Regular.ttf dir ok: True frames: 5
```

## 6. Common problems

| You see | Do this |
| --- | --- |
| `patchelf is required` | `sudo apt install patchelf` |
| `Nuitka-Scons:WARNING: You are not using ccache` | harmless; `sudo apt install ccache` to build faster |
| the file is very big / not compressed | `pip install zstandard` and build again |
| `ALSA lib ... cannot find card` lines | harmless, the machine has no sound card; set `SDL_AUDIODRIVER=dummy` to hide them |
| boxes instead of letters | the `fonts/` folder was not included: keep `--include-data-dir=fonts=fonts` |
| your images are missing | include their folder with `--include-data-dir` (or `EXTRA_DATA`) and build paths from `__file__` |
| `GLIBC_2.xx not found` on the target | build on an older distribution (or in a container of it) |
| `ModuleNotFoundError: ODE` while building | run the build from the folder that has `ODE.py`, or use `tools/build-elf.sh`, which sets `PYTHONPATH` |

## 7. Windows and macOS

The same Nuitka command works on Windows (it makes `app.exe`; add
`--windows-console-mode=disable` to hide the console) and on macOS
(`--macos-create-app-bundle`). A Linux ELF has to be built on Linux; WSL
on Windows works fine for that, and was used to test this guide.

## 8. License note

When you ship a binary that contains ODE, the AGPL-3.0 applies to ODE: give
your users the ODE source (a link to this repository is fine if you did
not change ODE; your changed `ODE.py` if you did). The bundled fonts keep
their own licenses, so ship `fonts/LICENSE-*.txt` along with the binary.

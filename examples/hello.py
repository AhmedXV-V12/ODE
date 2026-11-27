"""The smallest ODE program: a window with a text field and a button.

Run:   python examples/hello.py
Build: bash tools/build-elf.sh examples/hello.py      (Linux, makes hello.bin)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ODE import app, scene, column, center, label, button, text_field, toast


class Hello(scene):
    def on_enter(self, **data):
        self.name = text_field("What is your name?")
        form = column([
            label("Hello from ODE", size=34, bold=True),
            self.name,
            button("Say hello", kind="primary", on_click=self.greet),
        ], spacing=16)
        self.root = center(form, max_width=480, fill_width=True)

    def greet(self):
        toast("Hello, %s!" % (self.name.value or "world"), "success")


if __name__ == "__main__":
    # --frames N: draw N frames and exit (used to test built binaries)
    frames = int(sys.argv[sys.argv.index("--frames") + 1]) if "--frames" in sys.argv else None
    a = app("Hello ODE", size=(900, 600), fullscreen="--fullscreen" in sys.argv, quit_on_escape=True)
    if frames is None:
        a.run(Hello())
    else:
        a.switch(Hello())
        for _ in range(frames):
            a.frame()
        import ODE
        print("ODE", ODE.__version__, "font:", os.path.basename(ODE.ODE().FONT_PATH or "pygame default"),
              "dir ok:", os.path.isdir(os.path.join(ODE.ODE().DIR, "fonts")), "frames:", a.frames)

"""ODE showcase: every 2.0 widget on one screen.

Run:  python examples/showcase.py
      python examples/showcase.py --light       (light theme)
      python examples/showcase.py --fullscreen
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ODE import (ODE, app, scene, column, row, grid, panel, label, button, checkbox,
                 toggle, slider, progress_bar, radio_group, dropdown, text_area,
                 text_field, scroll_panel, scroll_list, tabs, menu_bar, window,
                 confirm, message_box, toast, file_picker)


class Showcase(scene):
    def on_enter(self, **data):
        self.progress = progress_bar(0.35, show_percent=True)
        self.busy = progress_bar(indeterminate=True, height=10)
        self.volume = slider(0, 100, 35, step=1, on_change=self.on_volume,
                             tooltip="Drag, use the wheel or the arrow keys")
        self.name = text_field("Your name")
        self.notes = text_area("Multi-line text area.\nSelect with Shift+arrows,\nCtrl+C / Ctrl+V / Ctrl+Z.",
                               placeholder="Write here...")
        self.notes.weight = 1

        controls = panel([
            checkbox("Check box", True, on_change=lambda v: toast("Check box: %s" % v)),
            toggle("Toggle switch", False, on_change=lambda v: toast("Toggle: %s" % ("on" if v else "off"),
                                                                     "success" if v else "warning")),
            label("Volume", size=18, color=ODE().theme["text_muted"]),
            self.volume,
            self.progress,
            self.busy,
            radio_group(["Small", "Medium", "Large"], 1, horizontal=True),
            dropdown(["Arabic", "English", "French", "German", "Spanish", "Turkish",
                      "Italian", "Japanese", "Korean", "Russian"], 1,
                     on_change=lambda i, v: toast("Language: " + v)),
        ], title="Controls", spacing=12)

        buttons = panel([
            row([button("Primary", kind="primary", on_click=lambda: toast("Primary clicked", "success")),
                 button("Normal", on_click=lambda: toast("Normal clicked")),
                 button("Danger", kind="danger", on_click=self.ask_delete)], spacing=10),
            row([button("Window", icon="menu", on_click=self.open_window),
                 button("Message", icon="info", on_click=lambda: message_box(
                     "Hello", "ODE dialogs block the screen until you answer them."))], spacing=10),
            row([button("Open file", icon="folder", on_click=self.pick_file),
                 button("", icon="settings", tooltip="Switch dark / light theme",
                        on_click=self.switch_theme)], spacing=10),
            self.name,
            label("نص عربي يظهر بشكل صحيح من اليمين لليسار 123", align="right"),
        ], title="Buttons and dialogs", spacing=12)

        files = scroll_list([("file", "item %02d" % i, i) for i in range(1, 41)],
                            on_activate=lambda i, it: toast("Opened " + it[1]), weight=1)
        long_page = column([label("Row %d inside a scroll panel" % i,
                                  tooltip="Tooltip for row %d" % i) for i in range(1, 31)],
                           padding=10, spacing=8)
        pages = tabs([
            ("Text area", column([self.notes], padding=4)),
            ("Scroll list", column([files], padding=4)),
            ("Scroll panel", scroll_panel(long_page)),
            ("Grid", grid([button("Cell %d" % i) for i in range(1, 13)], cols=3, padding=4)),
        ])
        pages.weight = 1

        bar = menu_bar([
            ("File", [("Open...", self.pick_file, "Ctrl+O"), ("Save", lambda: toast("Saved", "success"), "Ctrl+S"),
                      None, ("Quit", lambda: self.app.quit(), "Esc")]),
            ("View", [("Dark theme", lambda: self.set_theme("dark")),
                      ("Light theme", lambda: self.set_theme("light"))]),
            ("Help", [("About ODE", lambda: message_box("About", "ODE 2.0 - AGPL-3.0"))]),
        ])
        body = row([column([controls, buttons], spacing=14, weight=0),
                    column([pages], weight=1)], spacing=14, padding=16)
        body.weight = 1
        self.root = column([bar, body], spacing=0,
                           context_menu=[("Say hello", lambda: toast("Hello!")),
                                         ("Theme", self.switch_theme)])

    def on_volume(self, v):
        self.progress.value = v / 100.0

    def ask_delete(self):
        confirm("Delete everything?", "This is only a demo, nothing will be deleted.",
                on_result=lambda yes: toast("Deleted (not really)" if yes else "Cancelled",
                                            "danger" if yes else "info"), yes="Delete", danger=True)

    def open_window(self):
        window("A window", column([label("Drag me by the title bar.", wrap=True),
                                   toggle("Inside a window"),
                                   button("Close", on_click=lambda: w.close())], spacing=12),
               rect=(420, 200, 380, 240)).open()
        w = ODE().overlays.windows[-1]

    def pick_file(self):
        file_picker(on_pick=lambda p: toast("Picked: %s" % p if p else "No file picked")).open()

    def set_theme(self, name):
        ODE().set_theme(name)

    def switch_theme(self):
        self.set_theme("light" if ODE().theme["name"] == "dark" else "dark")


if __name__ == "__main__":
    a = app("ODE showcase", size=(1360, 820), fullscreen="--fullscreen" in sys.argv,
            theme="light" if "--light" in sys.argv else None, quit_on_escape=True)
    a.run(Showcase())

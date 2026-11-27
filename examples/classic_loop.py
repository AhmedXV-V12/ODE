"""ODE inside your own pygame loop (the ODE installer way), mixing the 1.0
helpers (shapes, text_field, mouse) with 2.0 widgets.

Run: python examples/classic_loop.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import ODE
from ODE import shapes, text_field, mouse, button, slider, toggle, column

ode = ODE.ODE()
ode.configure(size=(1000, 640), title="Classic loop")   # leave out for fullscreen
ode.start()
screen = ode.screen()
draw = shapes()
cursor = mouse().mouse_obj(screen)                      # ODE's own pointer

name = text_field("Device name", lower=True)
size = slider(10, 60, 30, step=1)
dark = toggle("Dark theme", True, on_change=lambda on: ode.set_theme("dark" if on else "light"))
done = button("Done", kind="primary", on_click=lambda: ODE.toast("Saved " + (name.value or "-"), "success"))
form = column([name, size, dark, done], spacing=14)
ode.focus.root = form                                   # Tab / Shift+Tab moves through these

running = True
while running:
    for event in ode.dexpy.event.get():
        if event.type == ode.dexpy.QUIT or (event.type == ode.dexpy.KEYDOWN and event.key == ode.dexpy.K_ESCAPE):
            running = False
        cursor["handle_event"](event)
        if ode.handle_event(event):                     # focus, popups, dialogs first
            continue
        form.handle_event(event)

    screen.fill(ode.theme["bg"])
    draw.text(screen, "ODE in a classic loop", 34, ode.theme["text"], 60, 40)
    draw.block_with_border_radius(screen, ode.theme["surface_alt"], (60, 100, 880, 4), 2)
    form.layout((60, 140, 420, 400))
    form.draw(screen)
    draw.circle(screen, ode.theme["accent"], (760, 300), int(size.value * 2))
    draw.text(screen, "size %d" % size.value, 22, ode.theme["text_muted"], 760, 440, align=1)
    ode.draw_overlays(screen)                           # toasts, tooltips, popups
    cursor["update"](screen)
    ode.dexpy.display.flip()
    ode.clock().tick(60)

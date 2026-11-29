# Changelog

## 2.0.1 - 2026-11-29

Fixed
- `text_area`: a click without a drag left an empty selection behind, so
  the second letter typed after the click replaced the first one
  ("My first" became "y first"), and Backspace/Delete could leave a wrong
  selection on screen. A click now selects nothing, and typing,
  Backspace and Delete always end the selection. Test:
  `test_text_area_click_then_type`.

## 2.0.0 - 2026-11-27

ODE becomes its own project. Everything from 1.0 is kept and still works
the same way; 2.0 only adds.

Added
- Widgets: `label`, `button` (normal/primary/danger/flat, icons),
  `checkbox`, `toggle`, `slider`, `progress_bar` (also indeterminate),
  `radio_group`, `dropdown`, `text_area` (multi-line, selection,
  clipboard, undo/redo), `image`, `icon`.
- Layout: `column`, `row` (also right to left), `grid`, `panel`,
  `center`, `spacer`, with weights and alignment. Layouts follow the
  screen size.
- `scroll_panel`, `scroll_list`, `tabs`, `menu_bar`, right-click
  `context_menu` on every widget.
- Draggable `window`, modal `dialog`, `message_box`, `confirm`,
  `file_picker`, `toast` notifications, tooltips.
- Themes: `dark` (the ODE look), `light`, JSON theme files with
  `extends`, `ODE().set_theme()`; `themes/ocean.json` example.
- Hover, press, focus and opening animations; `anim` and `mix` helpers.
- Arabic text: letter joining and right-to-left order built in, used by
  every widget and by the 1.0 drawing functions.
- Keyboard focus for every widget (Tab / Shift+Tab, Enter, Space,
  arrows); focus rings only after keyboard use.
- `app` main loop and `scene`s (`switch`, `push`, `pop`).
- `ODE().configure()`: a normal or resizable window besides fullscreen.
  `ODE().size()`, `render_text`, `text_size`, `font_for`,
  `handle_event`, `draw_overlays`.
- Fonts searched on Linux, Windows and macOS. Bundled Liberation Sans/Mono
  and DejaVu Sans (for Arabic) with their licenses.
- `mouse/m.png` pointer (and a drawn fallback), `shapes.border/line/
  shadow/gradient/icon/alpha_rect`, `shapes.text(align=1|2)`, Ctrl+V in
  `text_field`, `apps_mODE.list_dir`, `Tools.get_current_date`.
- `tools/build-elf.sh` and `docs/build-elf.md`: build an ODE program into
  one Linux ELF file with Nuitka.
- Tests (pytest, run without a screen) and examples.

Changed
- Comments are in English, and the installer-specific notes are now
  general.

## 1.0 - 2025/2026

`ODE.py` as shipped in ODE installer: `ODE`, `_ResourceManager`,
`shapes`, `text_field`, `apps_mODE`, `mouse`, `Tools`. Kept unchanged in
git as tag `v1.0`.

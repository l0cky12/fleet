# GTK4 + Python/PyGObject build notes (validated in headless container)

Authoring target: Windows "Settings" style desktop app cloned on Linux with Adwaita theme.
Real runtime host: Arch Linux + Hyprland (Wayland). Authoring box: headless Hermes LXC
(Debian, python3 3.13, NO GTK4 / PyGObject / display / brightnessctl / backlight).

## Reusable GTK4 (not GTK3) API conventions — passed py_compile + static wiring review

Use the Gtk4 object model. Key deltas vs Gtk3 that trip writers:
- `Gtk.Application` + `Gtk.ApplicationWindow` (Gtk4 window base), not `Gtk.Window` alone.
- `Gtk.ComboBoxText` for the resolution/orientation/refresh combos; `set_active`/`get_active_text`.
- `Gtk.Scale` for the brightness slider; signal `"value-changed"` (value in 0..100).
- `Gtk.Switch` for toggles; signal `"notify::active"`.
- `Gtk.CheckButton` in a radio group (group via `group=first` kwarg) for scale 100/125/150%.
- `Gtk.FlowBox` for the monitor arrangement tiles (set `Gtk.SelectionMode.NONE`); each tile
  has a `Gtk.Button` `"clicked"` handler + the primary tile a `Gtk.Switch` `"notify::active"`.
- Sidebar: `Gtk.ListBox` with `set_selection_mode(Gtk.SelectionMode.SINGLE)` and
  `"row-selected"` → switch the content `Gtk.Stack` page.
- Steam nav: 3-column = a header/titlebar label, left sidebar listbox, content stack.

## CSS theme

- `load_css()` in main.py/app: `Gtk.CssProvider()` → `provider.load_from_path(css_path)` →
  `Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), provider,
  Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)`.
- Guard with `try/except (ImportError, AttributeError)` — no display in a container → pass.
- Theme toggle: flip CSS classes on the window with `window.add_css_class("dark")` /
  `remove_css_class("dark")`; define `.light` / `.dark` in style.css. Adwaita accent (blue/teal)
  + rounded corners, keep Windows control order/layout.

## Hybrid brightness control (brightnessctl + preview fallback)

Detect at import: `shutil.which("brightnessctl")` AND `glob.glob("/sys/class/backlight/*")`.
- Both present → `mode="live"`; `set_brightness(pct)` runs `[brightnessctl, "set", f"{pct:.0f}%"]`
  (clamp pct to 0-100, `check=False`).
- Otherwise → `mode="preview"`; `set_brightness()` no-ops and returns False.
- Expose `mode` and a `get_mode()` helper; UI footer renders `"Brightness: {mode}"`.
- Slider `"value-changed"` calls `set_brightness()` ONLY when `mode == "live"`.

## Night-light gsettings stub

Persist a `Gtk.Switch` "Night light" via
`org.gnome.settings-daemon.plugins.color` key `night-light-enabled`, wrapped in try/except
(the schema is absent on minimal systems — that's fine; it's a stub).

## Headless validation recipe (what actually worked)

1. `python3 -m py_compile main.py display_control.py ui/*.py models/*.py` → all OK = syntax gate.
2. `grep -nE 'value-changed|notify::active|\.connect\("changed"|\.connect\("clicked"|row-selected|load_css|brightnessctl|mode'` across sources to confirm every contract signal is wired.
3. Confirm `display_control.mode == "preview"` here (no brightnessctl/backlight) and that the
   footer reads it — deterministic, provable without a display.
4. Verify `style.css` is actually loaded via `load_css` (grep in main.py).
5. Report honestly: syntax + static wiring confirmed; GUI NOT launched (deps/display missing
   on this box); must run on the real desktop.

## Dependency / run notes (for the README)

- Arch: `sudo pacman -S gtk4 python-gobject` (+ optional `gnome-settings-daemon` for the
  night-light gsettings path).
- brightnessctl live mode needs user in the `video` group: `sudo usermod -aG video $USER`.
- Run: `python3 main.py`. Resolution/orientation are preview-only (update mock tile labels;
  never xrandr/wlr-randr).

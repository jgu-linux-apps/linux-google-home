"""Start-up splash screen (shown while the window, devices and web tiles load)."""
from __future__ import annotations

import os

from gi.repository import Gdk, GdkPixbuf, Gtk

from . import VERSION
from .theme import ICON_DIR

W, H = 720, 420

CSS = b"""
window.lgh-splash, window.lgh-splash > overlay { background: transparent; }
.lgh-splash-version { font-weight: 700; font-size: 10.5pt; }
.lgh-splash-credit { font-size: 10.5pt; opacity: .75; }
.lgh-splash-dark .lgh-splash-version { color: #eef3ff; }
.lgh-splash-dark .lgh-splash-credit { color: #eef3ff; }
.lgh-splash-light .lgh-splash-version { color: #14213d; }
.lgh-splash-light .lgh-splash-credit { color: #14213d; }
progressbar.lgh-splash-bar trough { min-height: 3px; min-width: 180px; border: none;
    background: alpha(#7f7f7f, .22); border-radius: 2px; }
progressbar.lgh-splash-bar progress { min-height: 3px; border: none; border-radius: 2px;
    background-image: linear-gradient(to right, #4f86f7, #34c38f); }
"""


def splash_image(dark: bool) -> str:
    return os.path.join(ICON_DIR, f"splash-{'dark' if dark else 'light'}.png")


class Splash(Gtk.Window):
    def __init__(self, app, dark: bool):
        super().__init__(type=Gtk.WindowType.TOPLEVEL, title="Linux Google Home")
        self.set_application(app)
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_type_hint(Gdk.WindowTypeHint.SPLASHSCREEN)
        self.set_default_size(W, H)
        visual = self.get_screen().get_rgba_visual()
        if visual is not None:
            self.set_visual(visual)  # transparent rounded corners
        ctx = self.get_style_context()
        ctx.add_class("lgh-splash")
        ctx.add_class("lgh-splash-dark" if dark else "lgh-splash-light")
        css = Gtk.CssProvider()
        css.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(), css,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 5)

        over = Gtk.Overlay()
        pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(splash_image(dark), W, H, False)
        over.add(Gtk.Image.new_from_pixbuf(pb))

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4,
                      halign=Gtk.Align.START, valign=Gtk.Align.END)
        box.set_margin_start(52)
        box.set_margin_bottom(22)
        ver = Gtk.Label(label=f"Version {VERSION}", xalign=0)
        ver.get_style_context().add_class("lgh-splash-version")
        credit = Gtk.Label(label="Created by: JGu  ·  Supported by Claude", xalign=0)
        credit.get_style_context().add_class("lgh-splash-credit")
        self.bar = Gtk.ProgressBar(fraction=0.1)
        self.bar.set_margin_top(10)
        self.bar.set_halign(Gtk.Align.START)
        self.bar.get_style_context().add_class("lgh-splash-bar")
        for w in (ver, credit, self.bar):
            box.pack_start(w, False, False, 0)
        over.add_overlay(box)
        self.add(over)
        over.show_all()

    def step(self, fraction: float):
        self.bar.set_fraction(fraction)

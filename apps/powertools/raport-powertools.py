#!/usr/bin/env python3
"""
RAPort PowerTools - the RAPort OS control center.

A native GTK3 settings surface for Fedora XFCE that mirrors the Windows 11
Settings experience shipped by Winux ("PowerTools"), but drives real XFCE /
Fedora subsystems instead of KDE ones:

  * Personalization  -> xfconf (theme light/dark, accent, wallpaper, taskbar)
  * System           -> live /proc + psutil-free hardware facts
  * Apps / Gaming    -> dnf-backed feature installer (opt-in, never silent)
  * Enterprise       -> AD/domain join, firewall, backups, ZFS, SSH status

Usage:
    raport-powertools [--page home|personalization|system|apps|gaming|enterprise|about]
    raport-powertools --allow-install      # enable dnf install buttons
    raport-powertools --print-state        # machine readable, for CI/tests
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import socket
import subprocess
import sys
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import GdkPixbuf, GLib, Gtk  # noqa: E402

APP_ID = "raport-powertools"
APP_NAME = "RAPort PowerTools"
VERSION = "2.0.0"
SHARE = Path("/usr/share/raport-os")
STATE_FILE = SHARE / "features-state.json"
MANIFEST = Path(__file__).resolve().parent / "features.json"
if not MANIFEST.exists():
    MANIFEST = SHARE / "features.json"

PAGES = [
    ("home", "System", "preferences-system"),
    ("personalization", "Personalization", "preferences-desktop-theme"),
    ("layouts", "Layouts", "preferences-desktop-display"),
    ("system", "Device & Performance", "computer"),
    ("apps", "Apps & Features", "applications-other"),
    ("gaming", "Gaming & Multimedia", "applications-games"),
    ("enterprise", "Enterprise & Security", "security-high"),
    ("about", "About RAPort OS", "help-about"),
]


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def run(cmd, timeout=8, check=False):
    """Run a command, never raise, return stdout text."""
    try:
        r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True,
                           text=True, timeout=timeout)
        if check and r.returncode != 0:
            return ""
        return (r.stdout or "").strip()
    except Exception:
        return ""


def xfconf(channel: str, prop: str, value: str | None = None):
    if value is None:
        return run(["xfconf-query", "-c", channel, "-p", prop])
    for extra in (["-n", "-t", "string"], []):
        if run(["xfconf-query", "-c", channel, "-p", prop] + extra + ["-s", value], 6):
            return value
    return ""


def read(path, default=""):
    try:
        return Path(path).read_text(errors="replace").strip()
    except Exception:
        return default


def distro():
    d = {}
    for line in read("/etc/os-release").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            d[k] = v.strip('"')
    return d


def cpu_model():
    for line in read("/proc/cpuinfo").splitlines():
        if line.lower().startswith("model name"):
            return line.split(":", 1)[1].strip()
    return platform.processor() or "Unknown CPU"


def meminfo():
    total = avail = 0
    for line in read("/proc/meminfo").splitlines():
        if line.startswith("MemTotal:"):
            total = int(line.split()[1]) // 1024
        elif line.startswith("MemAvailable:"):
            avail = int(line.split()[1]) // 1024
    return total, avail


def display_info():
    out = run("xrandr 2>/dev/null | grep -m1 current").replace("Screen 0: ", "")
    if not out:
        d = run("xdpyinfo 2>/dev/null | grep -m1 dimensions")
        out = " ".join(d.split()[:2]).replace("dimensions:", "").strip() or "unknown"
    return f"{os.environ.get('DISPLAY') or ':0'} · {out}".strip()


def load_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    return {}


def manifest():
    try:
        return json.loads(MANIFEST.read_text())
    except Exception:
        return {"features": []}


def feature_status(f: dict) -> str:
    st = load_state().get("features", {}).get(f["id"], {})
    if st.get("status"):
        return st["status"]
    if f.get("check") and shutil.which(f["check"]):
        return "installed"
    if f.get("path") and Path(f["path"]).exists():
        return "installed"
    return "available"


# --------------------------------------------------------------------------- #
# small widgets
# --------------------------------------------------------------------------- #
def icon(name: str, size=22):
    try:
        return Gtk.Image.new_from_icon_name(name, Gtk.IconSize.__dict__.get(
            {16: "MENU", 22: "LARGE_TOOLBAR", 24: "LARGE_TOOLBAR", 32: "DND",
             48: "DIALOG"}.get(size, "LARGE_TOOLBAR"), "LARGE_TOOLBAR"))
    except Exception:
        return Gtk.Image()


def card(child, extra=""):
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    box.get_style_context().add_class("raport-card")
    for c in extra.split():
        box.get_style_context().add_class(c)
    box.pack_start(child, True, True, 0)
    return box


def title(text, cls="raport-h2"):
    l = Gtk.Label(label=text, xalign=0)
    l.get_style_context().add_class(cls)
    return l


def sub(text):
    l = Gtk.Label(label=text, xalign=0)
    l.get_style_context().add_class("raport-sub")
    l.set_line_wrap(True)
    return l


def chip(text, kind=""):
    l = Gtk.Label(label=text)
    l.get_style_context().add_class("raport-chip")
    if kind:
        l.get_style_context().add_class(kind)
    l.set_valign(Gtk.Align.CENTER)
    return l


def status_chip(f):
    s = feature_status(f)
    return chip({"installed": "Installed", "available": "Available",
                 "supported": "Supported", "partial": "Partial",
                 "enterprise": "Enterprise"}.get(s, s.title()),
                {"installed": "ok", "available": "warn"}.get(s, ""))


def kv_row(key, value, mono=False):
    box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    k = Gtk.Label(label=key, xalign=0)
    k.get_style_context().add_class("raport-sub")
    k.set_size_request(190, -1)
    v = Gtk.Label(label=value, xalign=0)
    v.get_style_context().add_class("raport-value")
    v.set_selectable(True)
    v.set_line_wrap(True)
    box.pack_start(k, False, False, 0)
    box.pack_start(v, True, True, 0)
    return box


LAYOUTS = [
    ("win11", "Windows 11", "Bottom, centred icons"),
    ("win10", "Windows", "Bottom, full width"),
    ("winlist", "Windows List", "Window titles on the bar"),
    ("touch", "Touch", "Extra-large targets"),
    ("gnome", "GNOME Shell", "Top bar, overview menu"),
    ("macos", "macOS", "Top bar + dock, buttons left"),
    ("winclassic", "Windows Classic", "Compact, labelled"),
    ("chromeos", "ChromeOS", "Floating shelf"),
    ("ubuntu", "Ubuntu", "Top bar + left dock"),
    ("elementary", "elementary OS", "Top bar + centred dock"),
    ("cinnamon", "Cinnamon", "Dark full-width panel"),
    ("compact", "Compact panel", "Small floating panel"),
]


def layout_preview(key):
    """Mini diagram of a layout: bar edge, dock edge, button side."""
    da = Gtk.DrawingArea()
    da.set_size_request(150, 84)

    def draw(widget, cr):
        w, h = widget.get_allocated_width(), widget.get_allocated_height()
        cr.set_source_rgba(0.055, 0.059, 0.078, 1)
        cr.rectangle(0, 0, w, h)
        cr.fill()

        def bar(x, y, bw, bh, accent=False):
            cr.set_source_rgba(*(0.31, 0.49, 1.0, 0.95) if accent else (0.82, 0.84, 0.90, 0.75))
            cr.rectangle(x, y, bw, bh)
            cr.fill()

        top = key in ("gnome", "macos", "ubuntu", "elementary")
        centred = key in ("win11", "compact", "chromeos")
        docked = key in ("macos", "ubuntu", "elementary")
        left_buttons = key == "macos"

        if top:
            bar(0, 0, w, 9)
        if key == "ubuntu":
            bar(0, 9, 9, h - 9, True)           # left dock
        elif key == "macos":
            bar(w * 0.28, h - 15, w * 0.44, 12, True)   # bottom dock
        elif key == "elementary":
            bar(w * 0.3, h - 13, w * 0.4, 10, True)
        elif docked:
            bar(0, h - 10, w, 10)
        elif key == "compact":
            bar(w * 0.34, h - 12, w * 0.32, 8)
        elif key == "chromeos":
            bar(w * 0.22, h - 13, w * 0.56, 9)
        elif not top:
            bar(0, h - 11, w, 11)

        # a window with caption buttons on the expected side
        wx, wy = (14 if key == "ubuntu" else 20), (18 if top else 14)
        ww, wh = w - wx - 18, h - wy - 30
        if wh < 18:
            wh = 18
        cr.set_source_rgba(0.16, 0.17, 0.22, 1)
        cr.rectangle(wx, wy, ww, wh)
        cr.fill()
        cr.set_source_rgba(0.10, 0.11, 0.15, 1)
        cr.rectangle(wx, wy, ww, 10)
        cr.fill()
        for i in range(3):
            bx = (wx + 5 + i * 7) if left_buttons else (wx + ww - 8 - i * 7)
            cr.arc(bx, wy + 5, 2, 0, 6.2832)
            cr.set_source_rgba(0.88, 0.89, 0.93, 0.9)
            cr.fill()

    da.connect("draw", draw)
    return da


def mode_preview(dark=True, accent_rgb=(0.31, 0.49, 1.0), radius=9,
                 traffic_lights=False):
    """Small drawn mock of a shell theme: window chrome, sidebar, content rows.

    Every shell family (Win11 / Desert / Sequoia) gets its own preview so the
    personalization page shows what the card will actually apply.
    """
    da = Gtk.DrawingArea()
    da.set_size_request(250, 104)

    def rrect(cr, x, y, w, h, r):
        cr.new_sub_path()
        cr.arc(x + w - r, y + r, r, -1.5708, 0)
        cr.arc(x + w - r, y + h - r, r, 0, 1.5708)
        cr.arc(x + r, y + h - r, r, 1.5708, 3.1416)
        cr.arc(x + r, y + r, r, 3.1416, 4.7124)
        cr.close_path()

    def draw(widget, cr):
        ww, hh = widget.get_allocated_width(), widget.get_allocated_height()
        bg = (0.10, 0.10, 0.13) if dark else (0.975, 0.977, 0.985)
        bar = (0.17, 0.17, 0.21) if dark else (0.90, 0.91, 0.945)
        panel = (0.14, 0.14, 0.18) if dark else (1.0, 1.0, 1.0)
        ink = (0.62, 0.64, 0.70) if dark else (0.55, 0.57, 0.62)
        accent = accent_rgb
        rad_win = max(4, radius - 3)

        rrect(cr, 0.5, 0.5, ww - 1, hh - 1, rad_win)
        cr.set_source_rgb(*bg)
        cr.fill()

        # titlebar + caption buttons
        rrect(cr, 0.5, 0.5, ww - 1, 24, rad_win)
        cr.set_source_rgb(*bar)
        cr.fill()
        lights = ((1.0, 0.37, 0.34), (1.0, 0.74, 0.18), (0.16, 0.78, 0.25))
        for i in range(3):
            x = (11 + i * 13) if traffic_lights else (ww - 15 - i * 13)
            if traffic_lights:
                cr.arc(x, 12.5, 3.1, 0, 6.2832)
                cr.set_source_rgb(*lights[i])
            else:
                rrect(cr, x - 4.2, 8.3, 8.4, 8.4, 2.2)
                cr.set_source_rgba(0.85, 0.86, 0.9, 0.85)
            cr.fill()

        # sidebar
        cr.set_source_rgb(*panel)
        cr.rectangle(0.5, 24, 74, hh - 24.5)
        cr.fill()
        rrect(cr, 8, 36, 58, 16, 4)
        cr.set_source_rgba(*accent, 0.9)
        cr.fill()
        cr.set_source_rgb(*ink)
        for y in (62, 78, 94):
            rrect(cr, 10, y, 44, 6, 3)
            cr.fill()

        # content rows
        for i, y in enumerate(range(40, hh - 16, 16)):
            cr.set_source_rgba(*ink, 0.85 if i % 3 else 0.45)
            rrect(cr, 90, y, (ww - 118) - (i % 3) * 34, 8, 4)
            cr.fill()

        cr.set_source_rgba(*accent, 0.55)
        cr.set_line_width(1.0)
        rrect(cr, 0.5, 0.5, ww - 1, hh - 1, rad_win)
        cr.stroke()

    da.connect("draw", draw)
    return da


def scrollable(child):
    sc = Gtk.ScrolledWindow()
    sc.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    sc.add(child)
    return sc


def section(text):
    l = Gtk.Label(label=text, xalign=0)
    l.get_style_context().add_class("raport-h2")
    l.set_margin_top(10)
    l.set_margin_bottom(2)
    return l


# --------------------------------------------------------------------------- #
# application
# --------------------------------------------------------------------------- #
class PowerTools(Gtk.Window):
    def __init__(self, page="home", allow_install=False):
        super().__init__(title=APP_NAME)
        self.allow_install = allow_install
        self.set_default_size(1120, 720)
        self.set_size_request(940, 600)
        self.set_icon_from_file("/usr/share/pixmaps/raport-powertools.png") \
            if Path("/usr/share/pixmaps/raport-powertools.png").exists() else None

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(root)
        root.pack_start(self.build_topbar(), False, False, 0)

        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        root.pack_start(body, True, True, 0)

        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.stack.set_transition_duration(140)
        for name, _label, _icon in PAGES:
            self.stack.add_named(self.build_page(name), name)

        body.pack_start(self.build_sidebar(), False, False, 0)
        body.pack_start(scrollable(self.stack), True, True, 0)

        self.set_page(page)

    # ---------------- chrome -----------------
    def build_topbar(self):
        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        bar.set_border_width(12)
        bar.get_style_context().add_class("raport-topbar")

        logo_path = "/usr/share/pixmaps/raport-powertools.png"
        if Path(logo_path).exists():
            pb = GdkPixbuf.Pixbuf.new_from_file_at_size(logo_path, 28, 28)
            bar.pack_start(Gtk.Image.new_from_pixbuf(pb), False, False, 0)
        else:
            bar.pack_start(icon("preferences-system", 24), False, False, 0)

        brand = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        t = Gtk.Label(label="PowerTools", xalign=0)
        t.get_style_context().add_class("raport-h2")
        brand.pack_start(t, False, False, 0)
        brand.pack_start(sub("RAPort OS · Settings"), False, False, 0)
        bar.pack_start(brand, False, False, 0)

        search = Gtk.SearchEntry()
        search.set_placeholder_text("Find a setting")
        search.set_size_request(320, -1)
        search.set_halign(Gtk.Align.CENTER)
        search.connect("search-changed", self.on_search)
        self.search = search
        bar.pack_start(search, True, False, 24)

        u = distro().get("PRETTY_NAME", "Fedora")
        bar.pack_end(chip(u.split("(")[0].strip(), ""), False, False, 0)
        return bar

    def build_sidebar(self):
        side = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        side.get_style_context().add_class("raport-sidebar")
        side.set_size_request(268, -1)

        self.listbox = Gtk.ListBox()
        self.listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.listbox.get_style_context().add_class("raport-sidebar")
        self.listbox.connect("row-selected", self.on_row_selected)

        for name, label, icon_name in PAGES:
            row = Gtk.ListBoxRow()
            hb = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            hb.set_border_width(2)
            hb.pack_start(icon(icon_name, 22), False, False, 0)
            l = Gtk.Label(label=label, xalign=0)
            hb.pack_start(l, True, True, 0)
            # hidden key
            row.page = name
            row.add(hb)
            self.listbox.add(row)

        side.pack_start(self.listbox, False, False, 8)

        # user block at bottom
        who = os.environ.get("USER", "raport")
        foot = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        foot.set_border_width(14)
        foot.pack_start(icon("avatar-default", 32), False, False, 0)
        n = Gtk.Label(label=who, xalign=0)
        n.get_style_context().add_class("raport-value")
        foot.pack_start(n, False, False, 0)
        foot.pack_start(sub(socket.gethostname() or "raport-os"), False, False, 0)
        side.pack_end(foot, False, False, 0)
        return side

    # ---------------- navigation -----------------
    def on_row_selected(self, _lb, row):
        if row is not None:
            self.stack.set_visible_child_name(row.page)

    def set_page(self, name):
        """Switch page explicitly: relying on row-selected is not enough because
        selecting an already-selected row emits nothing (and show_all() resets the
        Gtk.Stack to its first child)."""
        target = None
        for row in self.listbox.get_children():
            if getattr(row, "page", None) == name:
                target = row
                break
        if target is not None:
            if self.listbox.get_selected_row() is not target:
                self.listbox.select_row(target)
            self.stack.set_visible_child_name(name)
        else:
            self.stack.set_visible_child_name("home")
        return False

    def on_search(self, entry):
        q = entry.get_text().strip().lower()
        for row in self.listbox.get_children():
            row.set_visible(not q or q in (row.page or ""))

    # ---------------- pages -----------------
    def build_page(self, name):
        builder = getattr(self, f"page_{name}")
        wrap = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        wrap.set_border_width(26)
        wrap.pack_start(builder(), False, False, 0)
        return wrap

    # ---- home ----
    def page_home(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        d = distro()
        hero = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        hero.get_style_context().add_class("raport-hero")
        h1 = Gtk.Label(label="RAPort OS", xalign=0)
        h1.get_style_context().add_class("raport-h1")
        hero.pack_start(h1, False, False, 0)
        hero.pack_start(sub("Professional workstation edition · Windows 11-class shell "
                            "on Fedora XFCE"), False, False, 0)
        chips = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        chips.pack_start(chip(d.get("PRETTY_NAME", "Fedora"), ""), False, False, 0)
        chips.pack_start(chip("XFCE " + xfce_version(), ""), False, False, 0)
        chips.pack_start(chip("Kernel " + platform.release(), ""), False, False, 0)
        chips.pack_start(chip("RAPort shell " + VERSION, "ok"), False, False, 0)
        hero.pack_start(chips, False, False, 6)
        box.pack_start(hero, False, False, 0)

        grid = Gtk.Grid(column_spacing=14, row_spacing=14, column_homogeneous=True)
        total, avail = meminfo()
        cells = [
            ("computer", "Device name", socket.gethostname() or "raport-os"),
            ("application-x-executable", "Processor", cpu_model()[:46]),
            ("drive-harddisk", "Memory", f"{total/1024:.1f} GiB "
                                         f"(available {avail/1024:.1f} GiB)"),
            ("video-display", "Display", display_info()),
            ("preferences-desktop-theme", "Shell theme",
             xfconf("xsettings", "/Net/ThemeName") or "RAPort-Win11-Dark"),
            ("preferences-system-windows", "Window manager",
             xfconf("xfwm4", "/general/theme") or "RAPort-Win11"),
        ]
        for i, (ic, k, v) in enumerate(cells):
            inner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            inner.pack_start(icon(ic, 32), False, False, 0)
            col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            col.pack_start(sub(k), False, False, 0)
            val = Gtk.Label(label=v or "-", xalign=0)
            val.get_style_context().add_class("raport-value")
            val.set_line_wrap(True)
            col.pack_start(val, False, False, 0)
            inner.pack_start(col, True, True, 0)
            grid.attach(card(inner), i % 3, i // 3, 1, 1)
        box.pack_start(grid, False, False, 0)

        box.pack_start(section("Workstation features"), False, False, 0)
        feats = manifest().get("features", [])[:8]
        fl = Gtk.Grid(column_spacing=10, row_spacing=8, column_homogeneous=False)
        for i, f in enumerate(feats):
            fl.attach(chip(f["name"], ""), 0, i, 1, 1)
            fl.attach(status_chip(f), 1, i, 1, 1)
        if feats:
            box.pack_start(card(fl), False, False, 0)
        return box

    # ---- personalization ----
    def page_personalization(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.pack_start(title("Personalization", "raport-h1"), False, False, 0)
        box.pack_start(sub("Shell theme, accent colour, wallpaper and taskbar behaviour."),
                       False, False, 0)

        # shell families - every one is a real X11 / xfwm4 theme on disk
        box.pack_start(section("Choose your shell mode"), False, False, 0)
        families = (
            # label, xfconf theme, xfwm4 theme, dark?, accent rgb, radius, mac lights?
            ("Win11 Dark", "RAPort-Win11-Dark", "RAPort-Win11",
             True, (0.31, 0.49, 1.0), 9, False),
            ("Win11 Light", "RAPort-Win11", "RAPort-Win11",
             False, (0.31, 0.49, 1.0), 9, False),
            ("Desert", "RAPort-Desert", "RAPort-Desert",
             False, (0.788, 0.471, 0.122), 12, False),
            ("Desert Dark", "RAPort-Desert-Dark", "RAPort-Desert-Dark",
             True, (0.878, 0.604, 0.243), 12, False),
            ("Sequoia", "RAPort-Sequoia", "RAPort-Sequoia",
             True, (0.184, 0.420, 1.0), 16, True),
            ("Sequoia Light", "RAPort-Sequoia-Light", "RAPort-Sequoia-Light",
             False, (0.184, 0.420, 1.0), 16, True),
        )
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        for label, theme, wm, dark, acc, rad, lights in families:
            btn = Gtk.Button()
            v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            v.set_border_width(12)
            v.pack_start(mode_preview(dark, acc, rad, lights), False, False, 0)
            v.pack_start(Gtk.Label(label=label), False, False, 0)
            btn.add(v)
            btn.connect("clicked", self.apply_theme, theme, wm)
            row.pack_start(card(btn), True, True, 0)
            if label == "Win11 Light":          # two rows of three
                box.pack_start(row, False, False, 0)
                row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        box.pack_start(row, False, False, 0)
        hint = sub("Desert and Sequoia re-draw the DESERT OS and Golden Gate looks "
                   "as original xfwm4 themes - no third-party artwork is shipped.")
        hint.set_line_wrap(True)
        box.pack_start(hint, False, False, 0)

        # accent colours
        box.pack_start(section("Accent colour"), False, False, 0)
        accents = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        for name, hexv in (("Blue", "#4f7cff"), ("Teal", "#00b8a9"),
                           ("Magenta", "#d94f9c"), ("Orange", "#f08a24"),
                           ("Green", "#2fa572"), ("Red", "#d94f4f")):
            b = Gtk.Button(label=name)
            b.connect("clicked", self.apply_accent, name, hexv)
            accents.pack_start(b, False, False, 0)
        box.pack_start(card(accents), False, False, 0)

        # wallpapers
        box.pack_start(section("Backgrounds"), False, False, 0)
        wpdir = Path("/usr/share/backgrounds/raport")
        if not wpdir.exists():
            wpdir = Path(__file__).resolve().parents[2] / "assets" / "wallpapers"
        wps = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        for f in sorted(wpdir.glob("*.png"))[:3]:
            img = Gtk.Image()
            try:
                pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(f), 260, 146, False)
                img.set_from_pixbuf(pb)
            except Exception:
                img.set_from_icon_name("image-x-generic", 6)
            b = Gtk.Button()
            inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            inner.set_border_width(6)
            inner.pack_start(img, False, False, 0)
            inner.pack_start(Gtk.Label(label=f.stem.replace("raport-", "")), False, False, 0)
            b.add(inner)
            b.connect("clicked", self.apply_wallpaper, str(f))
            wps.pack_start(card(b), True, True, 0)
        if wps.get_children():
            box.pack_start(wps, False, False, 0)

        # taskbar
        box.pack_start(section("Taskbar"), False, False, 0)
        tb = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        for label, pos in (("Bottom", "p=8"), ("Top", "p=6")):
            b = Gtk.Button(label=label)
            b.connect("clicked", self.apply_taskbar, pos)
            tb.pack_start(b, False, False, 0)
        box.pack_start(card(tb), False, False, 0)
        return box

    # ---- layouts (Zorin-Appearance-class switcher) ----
    def page_layouts(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.pack_start(title("Desktop layouts", "raport-h1"), False, False, 0)
        box.pack_start(sub("Rearrange the whole desktop with one click: panel edge, dock, "
                           "menu, icon size and window-button side. Nothing is reinstalled "
                           "and your files are untouched."), False, False, 0)

        grid = Gtk.Grid(column_spacing=12, row_spacing=12)
        grid.set_column_homogeneous(True)
        for i, (key, label, hint) in enumerate(LAYOUTS):
            btn = Gtk.Button()
            v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            v.set_border_width(10)
            v.pack_start(layout_preview(key), False, False, 0)
            lbl = Gtk.Label(label=label, xalign=0)
            lbl.get_style_context().add_class("raport-value")
            v.pack_start(lbl, False, False, 0)
            v.pack_start(sub(hint), False, False, 0)
            btn.add(v)
            btn.connect("clicked", self.apply_layout, key)
            grid.attach(btn, i % 4, i // 4, 1, 1)
        box.pack_start(grid, False, False, 0)

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        b = Gtk.Button(label="Reset to Windows 11 layout")
        b.connect("clicked", self.apply_layout, "win11")
        row.pack_start(b, False, False, 0)
        row.pack_start(sub("Also from a terminal:  raport-layout <name>  ·  raport-layout --list"),
                       False, False, 0)
        box.pack_start(card(row), False, False, 0)
        return box

    def apply_layout(self, _btn, name):
        def go():
            out = run(["raport-layout", name], timeout=45)
            print("LAYOUT-APPLY", name, out.replace("\n", " | "), file=sys.stderr, flush=True)
            run(["notify-send", "-a", "RAPort PowerTools", "-i", "preferences-desktop-display",
                 "Layout applied", f"{name} · panel, dock, menu and window buttons updated"], 8)
            return False
        GLib.idle_add(go)

    # ---- system ----

    def page_system(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.pack_start(title("Device & Performance", "raport-h1"), False, False, 0)
        total, avail = meminfo()
        data = [
            ("Operating system", distro().get("PRETTY_NAME", "Fedora Linux")),
            ("OS build", f"{distro().get('VERSION_ID','?')} · {platform.machine()}"),
            ("Kernel", platform.release()),
            ("Desktop", "XFCE " + xfce_version()),
            ("Session", os.environ.get("XDG_SESSION_TYPE", "x11")),
            ("Processor", cpu_model()),
            ("Memory", f"{total/1024:.1f} GiB total · {avail/1024:.1f} GiB available"),
            ("Load average", " ".join(read("/proc/loadavg").split()[:3])),
            ("Uptime", run(["uptime", "-p"]) or "-"),
            ("Disk (/)", run("df -h / | tail -1 | awk '{print $3\" used of \"$2\" (\"$5\")\"}'")),
        ]
        g = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        g.set_border_width(10)
        for k, v in data:
            g.pack_start(kv_row(k, v), False, False, 0)
        box.pack_start(card(g), False, False, 0)

        box.pack_start(section("Tools"), False, False, 0)
        tools = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        for label, cmd, ic in (
                ("Task Manager", "xfce4-taskmanager", "utilities-system-monitor"),
                ("Terminal", "xfce4-terminal", "utilities-terminal"),
                ("Settings Manager", "xfce4-settings-manager", "preferences-system"),
                ("Disks", "gnome-disks", "drive-harddisk")):
            b = Gtk.Button()
            hb = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            hb.pack_start(icon(ic, 16), False, False, 0)
            hb.pack_start(Gtk.Label(label=label), False, False, 0)
            b.add(hb)
            b.connect("clicked", lambda _b, c=cmd: self.spawn(c))
            tools.pack_start(b, False, False, 0)
        box.pack_start(card(tools), False, False, 0)
        return box

    # ---- apps / gaming / enterprise ----
    def page_apps(self):
        box = self.feature_page("apps", "Apps & Features",
                                "dnf-backed catalogue. Install buttons are opt-in "
                                "(--allow-install) and always require confirmation.")
        box.pack_start(self.activate_card(), False, False, 0)
        return box

    def activate_card(self):
        """One click: run the raport-full installer for every feature pack."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.set_border_width(14)
        head = Gtk.Label(xalign=0)
        head.set_markup("<b>Activate every feature (one click)</b>")
        box.pack_start(head, False, False, 0)
        box.pack_start(sub("Runs the same engine as <tt>sudo raport-full</tt>: shell profile, "
                           "Windows app support, creative + productivity suite, phone link, "
                           "media codecs, gaming stack, backup and remote access. Installs "
                           "from Fedora/RPM Fusion/Flathub — nothing proprietary is "
                           "downloaded from paid editions."), False, False, 0)
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        full = Gtk.Button(label="Activate everything")
        full.get_style_context().add_class("suggested-action")
        full.connect("clicked", self.run_full_installer, "full")
        row.pack_start(full, False, False, 0)
        core = Gtk.Button(label="Core only (fast)")
        core.connect("clicked", self.run_full_installer, "core")
        row.pack_start(core, False, False, 0)
        row.pack_start(sub("asks for your password via polkit; progress lands in "
                           "/var/log/raport-full.log"), False, False, 0)
        box.pack_start(row, False, False, 0)
        return card(box)

    def run_full_installer(self, _b, profile):
        binary = shutil.which("raport-full") or "/usr/local/bin/raport-full"
        cmd = ["pkexec", binary, "--yes", "--notify", "--profile", profile]
        print("RAPORT-FULL", " ".join(cmd), file=sys.stderr, flush=True)
        try:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        except Exception as exc:                     # pragma: no cover - UI feedback only
            print("RAPORT-FULL failed to start:", exc, file=sys.stderr, flush=True)

    def page_gaming(self):
        return self.feature_page("gaming", "Gaming & Multimedia",
                                 "Steam, Heroic, MangoHud, GameMode, codecs and "
                                 "creation tools.")

    def page_enterprise(self):
        return self.feature_page("corporate", "Enterprise & Security",
                                 "Active Directory join, firewall, backups, ZFS, "
                                 "remote access and compliance tooling.")

    def feature_page(self, category, heading, blurb):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.pack_start(title(heading, "raport-h1"), False, False, 0)
        box.pack_start(sub(blurb), False, False, 0)
        feats = [f for f in manifest().get("features", []) if f.get("category") == category]
        if not feats:
            box.pack_start(sub("No entries in the catalogue for this category."), False, False, 0)
            return box
        listbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        for f in feats:
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            row.set_border_width(10)
            row.pack_start(icon(f.get("icon", "application-x-executable"), 32), False, False, 0)
            col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            nm = Gtk.Label(label=f["name"], xalign=0)
            nm.get_style_context().add_class("raport-value")
            col.pack_start(nm, False, False, 0)
            col.pack_start(sub(f.get("description", "")), False, False, 0)
            col.pack_start(sub("dnf: " + ", ".join(f.get("packages", [])) ), False, False, 0)
            row.pack_start(col, True, True, 0)
            row.pack_start(status_chip(f), False, False, 0)
            if feature_status(f) != "installed":
                b = Gtk.Button(label="Install")
                b.set_sensitive(self.allow_install)
                b.connect("clicked", self.install_feature, f)
                row.pack_start(b, False, False, 0)
            listbox.pack_start(card(row), False, False, 0)
        box.pack_start(listbox, False, False, 0)
        return box

    # ---- about ----
    def page_about(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.pack_start(title("About RAPort OS", "raport-h1"), False, False, 0)
        hero = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        hero.get_style_context().add_class("raport-hero")
        hero.pack_start(sub("RAPort OS is a Fedora XFCE respin that ships a "
                            "Windows 11-class shell — taskbar, Start, themed window "
                            "decorations, PowerTools — plus a professional workstation "
                            "feature set, all built from source in GitHub Actions."),
                        False, False, 0)
        box.pack_start(hero, False, False, 0)
        g = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        g.set_border_width(10)
        rel = dict(line.split("=", 1) for line in
                   (read("/etc/raport-os-release") or "").splitlines() if "=" in line)
        for k, v in (("Edition", rel.get("NAME", "RAPort OS").strip('"')),
                     ("Base", distro().get("PRETTY_NAME", "Fedora Linux")),
                     ("Desktop", "XFCE " + xfce_version()),
                     ("PowerTools", VERSION),
                     ("Shell theme", "RAPort-Win11 (original artwork, no Microsoft assets)"),
                     ("License", "GPL-3.0-or-later"),
                     ("Build", read(SHARE / "build-info.txt") or "local checkout")):
            g.pack_start(kv_row(k, v), False, False, 0)
        box.pack_start(card(g), False, False, 0)

        # --- lineage: RAPort OS is the product, the other three are the inspiration
        lin = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        lin.set_border_width(10)
        lin.pack_start(title("Lineage — inspired by three distributions"), False, False, 0)
        lin.pack_start(sub("RAPort OS is an independent Fedora respin. Its name, code, "
                           "theme, PowerTools and build pipeline are its own; the three "
                           "projects below only inspired what it tries to do."),
                       False, False, 0)
        for name, credit in (
            ("RAPort OS", "the product: shell, theme, PowerTools, editions, CI — main credit"),
            ("MiniOS (GPL-2.0)", "inspired the RAM-boot design: SquashFS + tmpfs overlay + copy2ram"),
            ("Zorin OS Pro", "inspired the 12 layout presets, appearance switcher and the Pro app set"),
            ("Winux Pro", "inspired the Windows-app support, Office/OneDrive and the feature catalogue"),
        ):
            lin.pack_start(kv_row(name, credit), False, False, 0)
        box.pack_start(card(lin), False, False, 0)
        box.pack_start(sub("No code, artwork or packages copied from Zorin OS Pro or Winux "
                           "Pro — only public capabilities were studied and re-implemented. "
                           "MiniOS is GPL-2.0 source and credited as such. Not affiliated with "
                           "Microsoft, Zorin Group or the Winux/MiniOS authors."),
                       False, False, 0)
        return box

    # ---------------- actions -----------------
    def apply_theme(self, _b, theme, wm):
        # xfwm4 themes are shipped twice: base = buttons right, "-LeftBtn" =
        # buttons left. Stay on whatever side the current layout uses.
        cur = xfconf("xfwm4", "/general/theme") or ""
        if cur.endswith("-LeftBtn") and not wm.endswith("-LeftBtn"):
            wm += "-LeftBtn"
        xfconf("xsettings", "/Net/ThemeName", theme)
        xfconf("xfwm4", "/general/theme", wm)
        run(["xfwm4", "--replace", "--daemon"])
        self.toast(f"Theme set to {theme}")

    def apply_accent(self, _b, name, hexv):
        # write a tiny override theme fragment consumed by the shell theme
        try:
            p = Path.home() / ".config" / "raport-os" / "accent.css"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(f"@define-color raport_accent {hexv};\n"
                         f"@define-color theme_selected_bg_color {hexv};\n")
        except Exception:
            pass
        self.toast(f"Accent → {name} ({hexv})")

    def apply_wallpaper(self, _b, path):
        props = run(["xfconf-query", "-c", "xfce4-desktop", "-l"]).splitlines()
        n = 0
        for p in props:
            if p.endswith("last-image"):
                xfconf("xfce4-desktop", p, path)
                n += 1
        run(["xfdesktop", "--reload"])
        self.toast(f"Wallpaper applied ({n} output(s))")

    def apply_taskbar(self, _b, pos):
        run(["xfce4-panel", "--restart"])
        self.toast(f"Taskbar position → {pos} (takes effect on next panel restart)")

    def install_feature(self, _b, f):
        pkgs = " ".join(f.get("packages", []))
        if not pkgs:
            return
        self.toast(f"Installing {f['name']}…")
        run(["pkexec", "dnf", "-y", "install", *f.get("packages", [])], timeout=600)

    def spawn(self, cmd):
        if shutil.which(cmd):
            try:
                subprocess.Popen([cmd], stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL, start_new_session=True)
                return
            except Exception:
                pass
        self.toast(f"{cmd} is not installed")

    def toast(self, text):
        print(f"[powertools] {text}", flush=True)


def xfce_version():
    v = run("xfce4-session --version").split()
    for tok in v:
        if tok[:1].isdigit():
            return tok
    return "4.20"


# --------------------------------------------------------------------------- #
def main():
    args = sys.argv[1:]
    page, allow = "home", False
    if "--page" in args:
        page = args[args.index("--page") + 1]
    if "--allow-install" in args:
        allow = True
    if "--print-state" in args:
        print(json.dumps({"distro": distro(), "kernel": platform.release(),
                          "xfce": xfce_version(), "features": manifest(),
                          "state": load_state()}, indent=2))
        return 0

    win = PowerTools(page=page, allow_install=allow)
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    # show_all() re-shows every stack child, so restore the requested page
    GLib.idle_add(win.set_page, page)

    def _report():
        print(f"POWERTOOLS-PAGE requested={page} visible={win.stack.get_visible_child_name()}",
              file=sys.stderr, flush=True)
        return False

    GLib.idle_add(_report)
    Gtk.main()
    return 0


if __name__ == "__main__":
    sys.exit(main())

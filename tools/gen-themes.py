#!/usr/bin/env python3
"""Generate the RAPort OS shell themes (xfwm4 window decorations + GTK3/GTK4 CSS).

    python3 tools/gen-themes.py            # write theme/RAPort-Desert* and RAPort-Sequoia*
    python3 tools/gen-themes.py --check    # verify every theme has a complete file set

Two design languages, re-implemented from scratch for X11/XFCE:

* ``desert``   — inspired by DESERT OS (warm sand light theme, top bar + bottom dock,
                 soft 12 px rounded corners, large surfaces)
* ``sequoia``  — inspired by Golden Gate Shell / macOS Sequoia (dark "glass" chrome,
                 16 px corners, traffic-light close/hide/maximize controls)

No image, QML file or stylesheet from those projects is copied: the palettes, radii and
button geometry are re-drawn here with Pillow, and the CSS is written against Adwaita.
Both are full xfwm4 themes: title pieces, every button state, every frame edge/corner.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
THEMES = ROOT / "theme"

SPECS = {
    # warm, sandy light theme with amber accent — DESERT-inspired
    "RAPort-Desert": dict(
        family="desert", dark=False, tb=40, radius=12, btn=34,
        top=(250, 246, 238), bottom=(240, 233, 220),
        border=(206, 194, 174), text="#3a2f1d", text_inactive="#9a8d78",
        accent="#c9781f", inactive_top=(246, 243, 237), inactive_bottom=(240, 236, 228),
        win_bg="#faf6ee", card="rgba(255,255,255,0.92)", stroke="rgba(120,96,60,0.16)",
        sidebar="#f2ebdd", style="sand",
    ),
    "RAPort-Desert-Dark": dict(
        family="desert", dark=True, tb=40, radius=12, btn=34,
        top=(48, 41, 33), bottom=(34, 29, 23),
        border=(20, 17, 13), text="#f3e9d8", text_inactive="#8b7d69",
        accent="#e09a3e", inactive_top=(42, 36, 29), inactive_bottom=(33, 28, 22),
        win_bg="#241f19", card="rgba(255,255,255,0.055)", stroke="rgba(255,255,255,0.09)",
        sidebar="#2c251d", style="sand",
    ),
    # dark glass chrome with traffic lights — Golden Gate / Sequoia-inspired
    "RAPort-Sequoia": dict(
        family="sequoia", dark=True, tb=44, radius=16, btn=30,
        top=(38, 40, 48), bottom=(26, 27, 33),
        border=(14, 15, 19), text="#f2f4f8", text_inactive="#8e94a3",
        accent="#3f8cff", inactive_top=(33, 35, 42), inactive_bottom=(24, 25, 31),
        win_bg="#1d1f25", card="rgba(255,255,255,0.07)", stroke="rgba(255,255,255,0.11)",
        sidebar="#22242b", style="glass",
    ),
    "RAPort-Sequoia-Light": dict(
        family="sequoia", dark=False, tb=44, radius=16, btn=30,
        top=(248, 249, 252), bottom=(238, 240, 246),
        border=(198, 202, 214), text="#1d2129", text_inactive="#8b91a0",
        accent="#2f6bff", inactive_top=(244, 245, 249), inactive_bottom=(236, 238, 244),
        win_bg="#f6f7fb", card="rgba(255,255,255,0.86)", stroke="rgba(30,40,70,0.14)",
        sidebar="#eef1f7", style="glass",
    ),
}

# macOS-style traffic lights: (fill, hover, pressed)
LIGHTS = {
    "close": ((255, 95, 87), (255, 130, 122), (205, 66, 59)),
    "hide": ((254, 188, 46), (255, 208, 90), (204, 148, 27)),
    "maximize": ((40, 200, 64), (92, 222, 110), (24, 158, 48)),
    "maximize-toggled": ((40, 200, 64), (92, 222, 110), (24, 158, 48)),
    "shade": ((168, 175, 190), (196, 202, 214), (128, 134, 148)),
    "stick": ((168, 175, 190), (196, 202, 214), (128, 134, 148)),
    "menu": ((168, 175, 190), (196, 202, 214), (128, 134, 148)),
}

# neutral caption glyphs, tuned per theme so they stay legible on light chrome
GREYS = {
    "dark":  {"base": (168, 175, 190), "hover": (196, 202, 214), "press": (128, 134, 148),
              "inactive": (74, 76, 84), "glyph": (28, 28, 32, 215),
              "glyph_inactive": (198, 202, 212, 205)},
    "light": {"base": (108, 114, 128), "hover": (78, 84, 96), "press": (140, 146, 160),
              "inactive": (206, 203, 197), "glyph": (250, 250, 252, 235),
              "glyph_inactive": (112, 106, 96, 230)},
}

BUTTONS = list(LIGHTS)
STATES = ["active", "active-prelight", "active-pressed",
          "inactive", "inactive-prelight", "inactive-pressed"]


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


def vgrad(size, top, bottom):
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=lerp(top, bottom, y / max(1, h - 1)) + (255,))
    return img


def rounded_mask(size, radius, corners=(True, True, True, True)):
    w, h = size
    m = Image.new("L", (w * 4, h * 4), 0)
    d = ImageDraw.Draw(m)
    tl, tr, br, bl = corners
    d.rounded_rectangle([0, 0, w * 4 - 1, h * 4 - 1], radius=radius * 4, fill=255)
    # square off the corners that must not be rounded
    for on, box in ((tl, (0, 0, radius * 4, radius * 4)),
                    (tr, (w * 4 - radius * 4, 0, w * 4, radius * 4)),
                    (br, (w * 4 - radius * 4, h * 4 - radius * 4, w * 4, h * 4)),
                    (bl, (0, h * 4 - radius * 4, radius * 4, h * 4))):
        if not on:
            d.rectangle(box, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def paste_rounded(canvas, img, xy, radius, corners):
    mask = rounded_mask(img.size, radius, corners)
    canvas.paste(img, xy, mask)


def title_piece(spec, active, part):
    tb, r = spec["tb"], spec["radius"]
    top = spec["top"] if active else spec["inactive_top"]
    bot = spec["bottom"] if active else spec["inactive_bottom"]
    w = r + 6 if part in ("left", "right") else 48
    img = vgrad((w, tb), top, bot)
    if spec["style"] == "glass":
        # a single soft highlight band, like a translucent menu bar
        hl = Image.new("RGBA", (w, tb), (0, 0, 0, 0))
        d = ImageDraw.Draw(hl)
        d.rectangle([0, 0, w, 2], fill=(255, 255, 255, 40))
        img = Image.alpha_composite(img, hl)
    corners = {"left": (True, False, False, False),
               "right": (False, True, False, False)}.get(part, (False, False, False, False))
    out = Image.new("RGBA", (w, tb), (0, 0, 0, 0))
    paste_rounded(out, img, (0, 0), r, corners)
    # 1 px top border + outer edge lines
    d = ImageDraw.Draw(out)
    bd = spec["border"] + (255,)
    if part == "left":
        d.arc([0, 0, r * 2, r * 2], 180, 270, fill=bd, width=1)
        d.line([(0, r), (0, tb - 1)], fill=bd)
        d.line([(r, 0), (w - 1, 0)], fill=bd)
    elif part == "right":
        d.arc([w - r * 2 - 1, 0, w - 1, r * 2], 270, 360, fill=bd, width=1)
        d.line([(w - 1, r), (w - 1, tb - 1)], fill=bd)
        d.line([(0, 0), (w - r, 0)], fill=bd)
    else:
        d.line([(0, 0), (w - 1, 0)], fill=bd)
    return out


def frame_edge(spec, active, part):
    tb, r = spec["tb"], spec["radius"]
    bd = spec["border"] + (255,)
    if part in ("left", "right"):
        img = Image.new("RGBA", (4, 64), bd)
        return img
    if part == "bottom":
        img = Image.new("RGBA", (64, r), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 63, r - 1], fill=bd)
        return img
    # corners
    size = (r + 6, tb) if part.startswith("top") else (r, r)
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if part == "top-left":
        d.arc([0, 0, r * 2, r * 2], 180, 270, fill=bd, width=1)
        d.line([(0, r), (0, tb - 1)], fill=bd)
        d.line([(r, 0), (size[0] - 1, 0)], fill=bd)
    elif part == "top-right":
        d.arc([size[0] - r * 2 - 1, 0, size[0] - 1, r * 2], 270, 360, fill=bd, width=1)
        d.line([(size[0] - 1, r), (size[0] - 1, tb - 1)], fill=bd)
        d.line([(0, 0), (size[0] - r, 0)], fill=bd)
    elif part == "bottom-left":
        d.arc([0, 0, r * 2, r * 2], 90, 180, fill=bd, width=1)
        d.line([(0, 0), (0, size[1] - r)], fill=bd)
        d.line([(r, size[1] - 1), (size[0] - 1, size[1] - 1)], fill=bd)
    else:  # bottom-right
        d.arc([size[0] - r * 2 - 1, 0, size[0] - 1, r * 2], 0, 90, fill=bd, width=1)
        d.line([(size[0] - 1, 0), (size[0] - 1, size[1] - r)], fill=bd)
        d.line([(0, size[1] - 1), (size[0] - r, size[1] - 1)], fill=bd)
    return img


def button(spec, name, state):
    tb = spec["tb"]
    w = spec["btn"] if spec["family"] == "sequoia" else spec["btn"]
    active = state.startswith("active")
    img = Image.new("RGBA", (w, tb), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    grey = GREYS["dark" if spec["dark"] else "light"]
    base, hover, press = LIGHTS[name]
    if name not in ("close", "hide") and not name.startswith("maximize"):
        base, hover, press = grey["base"], grey["hover"], grey["press"]
    if not active:
        base = grey["inactive"]
        hover = press = base
    col = base if "-prelight" not in state and "-pressed" not in state else (
        hover if "-prelight" in state else press)

    if spec["family"] == "sequoia":
        # traffic light: 12 px circle, centred
        rr = 6
        cx, cy = w // 2, tb // 2
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (255,))
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], 200, 340, fill=(255, 255, 255, 70), width=1)
        classic = name in ("menu", "shade", "stick")
        if "-prelight" in state or classic:   # lights show their glyph on hover only
            gl = grey["glyph"] if active or classic else grey["glyph_inactive"]
            if name in ("close",):
                d.line([(cx - 3, cy - 3), (cx + 3, cy + 3)], fill=gl, width=1)
                d.line([(cx - 3, cy + 3), (cx + 3, cy - 3)], fill=gl, width=1)
            elif name in ("hide",):
                d.line([(cx - 3, cy), (cx + 3, cy)], fill=gl, width=1)
            elif name.startswith("maximize"):
                d.rectangle([cx - 3, cy - 3, cx + 3, cy + 3], outline=gl)
            elif name == "shade":
                d.polygon([(cx - 3, cy - 1), (cx + 3, cy - 1), (cx, cy + 3)], fill=gl)
            elif name == "stick":
                d.rectangle([cx - 2, cy - 3, cx + 2, cy + 3], outline=gl)
            else:
                for dy in (-3, 0, 3):
                    d.line([(cx - 3, cy + dy), (cx + 3, cy + dy)], fill=gl, width=1)
        return img

    # desert family: rounded square control with a glyph
    r = 7
    d.rounded_rectangle([6, (tb - 20) // 2, w - 6, (tb + 20) // 2], radius=r,
                        fill=col + (255,) if active else (col + (90,)))
    gl = grey["glyph"] if active else grey["glyph_inactive"]
    if active and name not in ("close", "hide") and not name.startswith("maximize"):
        gl = (255, 252, 246, 235) if spec["dark"] else (250, 248, 244, 235)
    cx, cy = w // 2, tb // 2
    if name == "close":
        d.line([(cx - 4, cy - 4), (cx + 4, cy + 4)], fill=gl, width=2)
        d.line([(cx - 4, cy + 4), (cx + 4, cy - 4)], fill=gl, width=2)
    elif name == "hide":
        d.line([(cx - 5, cy), (cx + 5, cy)], fill=gl, width=2)
    elif name.startswith("maximize"):
        d.rectangle([cx - 5, cy - 5, cx + 5, cy + 5], outline=gl, width=2)
    elif name == "shade":
        d.polygon([(cx - 5, cy - 2), (cx + 5, cy - 2), (cx, cy + 4)], fill=gl)
    elif name == "stick":
        d.rectangle([cx - 3, cy - 6, cx + 3, cy + 4], outline=gl, width=2)
    else:
        for dy in (-5, 0, 5):
            d.line([(cx - 5, cy + dy), (cx + 5, cy + dy)], fill=gl, width=2)
    return img


def themerc(spec, button_layout):
    return f"""# RAPort OS - {spec['family']} window decorations for xfwm4 (generated)
# Run tools/gen-themes.py to re-render every piece of this theme.
active_text_color={spec['text']}
active_text_shadow_color=#00000000
active_text_shadow_delta_x=0
active_text_shadow_delta_y=0
inactive_text_color={spec['text_inactive']}
inactive_text_shadow_color=#00000000
title_shadow_active=false
title_shadow_inactive=false
title_vertical_offset_active=2
title_vertical_offset_inactive=2
title_horizontal_offset=8
button_offset=0
button_spacing={0 if spec['family'] == 'sequoia' else 4}
button_layout={button_layout}
maximized_offset=0
show_app_icon=false
"""


def gtk_css(spec):
    glass = spec["style"] == "glass"
    radius = spec["radius"]
    menu_bg = "rgba(30,32,40,0.86)" if glass and spec["dark"] else (
        "rgba(248,250,255,0.90)" if glass else area_bg(spec))
    panel_bg = "rgba(24,26,32,0.72)" if glass and spec["dark"] else (
        "rgba(250,250,253,0.80)" if glass else area_bg(spec))
    return f"""/* RAPort OS - {spec['family']}{' dark' if spec['dark'] else ' light'} shell theme
 * Generated by tools/gen-themes.py. Adwaita base + RAPort palette.
 * Inspired by {'Golden Gate Shell / macOS Sequoia' if glass else 'DESERT OS'} — re-drawn, not copied.
 */
@import url("resource:///org/gtk/libgtk/theme/Adwaita/gtk-contained{'-dark' if spec['dark'] else ''}.css");

@define-color raport_accent {spec['accent']};
@define-color raport_mica   {spec['win_bg']};
@define-color raport_text   {spec['text']};
@define-color theme_selected_bg_color @raport_accent;

window, .background {{ background-color: @raport_mica; color: @raport_text; }}

headerbar, .titlebar {{
  background-image: {'linear-gradient(180deg, rgba(255,255,255,0.10), rgba(255,255,255,0.02))' if glass else 'none'};
  background-color: {spec['top'] and '#%02x%02x%02x' % spec['top']};
  border: none; border-bottom: 1px solid {spec['stroke']};
  min-height: {spec['tb'] - 6}px; padding: 0 8px; box-shadow: none;
  border-top-left-radius: {radius}px; border-top-right-radius: {radius}px;
}}
headerbar button, .titlebar button {{
  background-image: none; background-color: transparent; border: none;
  border-radius: {max(6, radius - 6)}px; padding: 4px 10px; box-shadow: none;
}}
headerbar button:hover, .titlebar button:hover {{ background-color: alpha(@raport_accent, .22); }}

button {{
  background-image: none; background-color: {spec['card']};
  border: 1px solid {spec['stroke']}; border-radius: {max(8, radius - 4)}px;
  padding: 6px 13px; box-shadow: none;
}}
button:hover {{ background-color: alpha(@raport_accent, .16); }}
button:active, button:checked {{ background-color: alpha(@raport_accent, .26); }}
button.suggested-action {{ background-color: @raport_accent; color: #fff; border-color: transparent; }}
button.flat {{ background-color: transparent; border-color: transparent; }}

entry, spinbutton, searchentry {{
  background-image: none; background-color: {spec['card']};
  border: 1px solid {spec['stroke']}; border-radius: {max(8, radius - 4)}px; padding: 6px 10px;
}}
entry:focus, searchentry:focus {{ border-color: @raport_accent; }}

.view, treeview.view, list, listbox {{ background-color: transparent; }}
.view:selected, list row:selected {{ background-color: alpha(@raport_accent,.26); border-radius: {max(6, radius - 8)}px; }}
.sidebar, placessidebar, .navigation-sidebar {{
  background-color: {spec['sidebar']}; border-right: 1px solid {spec['stroke']};
}}
notebook > header tab:checked {{ background-color: {spec['card']}; box-shadow: inset 0 -2px @raport_accent; }}

menu, .menu, popover, .popover, popover.background {{
  background-color: {menu_bg}; border: 1px solid {spec['stroke']};
  border-radius: {max(10, radius - 2)}px; padding: 6px;
  box-shadow: 0 16px 34px rgba(0,0,0,{'0.52' if spec['dark'] else '0.18'});
}}
menuitem {{ padding: 7px 11px; border-radius: {max(6, radius - 8)}px; }}
menuitem:hover {{ background-color: alpha(@raport_accent,.20); }}
scrollbar slider {{ background-color: alpha(@raport_text,.28); border-radius: 8px; min-width: 7px; border: none; }}

/* XFCE panel: bar/dock glass + rounded ends (this is what X11 actually draws) */
.xfce4-panel {{ background-color: {panel_bg}; border-radius: {max(12, radius - 2)}px; }}
.xfce4-panel.background {{ background-color: {panel_bg}; }}
.xfce4-panel button {{ background-color: transparent; border: none; box-shadow: none; padding: 2px 4px; }}
.xfce4-panel button:checked {{ background-color: alpha(@raport_accent,.28); border-radius: {max(8, radius - 6)}px; }}
.xfce4-panel .tasklist button {{ border-radius: {max(8, radius - 6)}px; }}

.raport-card {{ background-color: {spec['card']}; border: 1px solid {spec['stroke']}; border-radius: {max(10, radius - 4)}px; padding: 4px; }}
.raport-hero {{
  background-image: linear-gradient(135deg, alpha(@raport_accent,.28) -25%, alpha(@raport_accent,.04) 65%);
  border: 1px solid {spec['stroke']}; border-radius: {radius}px; padding: 18px 20px;
}}
.raport-sidebar {{ background-color: {spec['sidebar']}; border-right: 1px solid {spec['stroke']}; }}
.raport-sidebar row {{ padding: 9px 12px; border-radius: {max(8, radius - 6)}px; margin: 1px 6px; }}
.raport-sidebar row:selected {{ background-color: alpha(@raport_accent,.24); box-shadow: inset 3px 0 @raport_accent; }}
.raport-h1 {{ font-size: 19pt; font-weight: 800; }}
.raport-h2 {{ font-size: 12pt; font-weight: 700; }}
.raport-sub {{ color: {'#a9afbd' if spec['dark'] else '#5c5f6b'}; font-size: 9.5pt; }}
.raport-value {{ font-size: 11pt; font-weight: 700; }}
.raport-chip {{ background-color: alpha(@raport_text,.10); border-radius: 999px; padding: 2px 10px; font-size: 8.5pt; }}
.raport-chip.ok {{ background-color: #dcf5e4; color: #14663a; }}
.raport-chip.warn {{ background-color: #fdf0d5; color: #8a5b00; }}
.raport-chip.missing {{ background-color: #fbe0e5; color: #94202f; }}
"""


def area_bg(spec):
    return spec["win_bg"]


def gtk4_css(spec):
    return f"""/* RAPort OS - {spec['family']} GTK4 (accent + radii to match the GTK3 shell) */
@define-color accent_bg_color {spec['accent']};
@define-color accent_color {spec['accent']};
@define-color window_bg_color {spec['win_bg']};
@define-color window_fg_color {spec['text']};
window {{ border-radius: {max(8, spec['radius'] - 6)}px; }}
headerbar {{ min-height: {spec['tb'] - 8}px; }}
"""


def index_theme(spec, name, button_layout):
    icon = "icon:minimize,maximize,close" if button_layout.startswith("O|") else \
        "close,minimize,maximize:"
    return f"""[Desktop Entry]
Type=X-GNOME-Metatheme
Name={name}
Comment=RAPort OS shell theme ({spec['family']}, {'dark' if spec['dark'] else 'light'}) — original artwork
Encoding=UTF-8

[X-GNOME-Metatheme]
GtkTheme={name}
MetacityTheme={name}
IconTheme=Adwaita
CursorTheme=Adwaita
ButtonLayout={icon}
"""


def render_theme(name, spec):
    base = THEMES / name
    xf = base / "xfwm4"
    for d in (xf, base / "gtk-3.0", base / "gtk-4.0"):
        d.mkdir(parents=True, exist_ok=True)

    for active in (True, False):
        for part in ("left", "right", "mid"):
            for i in range(1, 6):
                p = "left" if (i == 1 and part == "left") else (
                    "right" if (i == 3 and part == "right") else "mid")
                img = title_piece(spec, active, p)
                img.save(xf / f"title-{i}-{'active' if active else 'inactive'}.png")
                if i > 1:      # other pieces share the same art
                    img.save(xf / f"title-{i}-{'active' if active else 'inactive'}.png")

    for active in (True, False):
        sfx = "active" if active else "inactive"
        for part in ("left", "right", "bottom", "top-left", "top-right",
                     "bottom-left", "bottom-right"):
            frame_edge(spec, active, part).save(xf / f"{part}-{sfx}.png")

    # maximize buttons swap art when toggled; shade/stick/menu exist for completeness
    for btn in BUTTONS:
        for state in STATES:
            button(spec, btn, state).save(xf / f"{btn}-{state}.png")

    # xfwm4 prefers XPM when both exist, and XPM is what gives it the window shape on
    # X11 — so every button is also written as a 2-colour XPM with 1-bit transparency.
    for btn in BUTTONS:
        for state in STATES:
            png = xf / f"{btn}-{state}.png"
            (xf / f"{btn}-{state}.xpm").write_text(png_to_xpm(png))

    # xfwm4 reads button_layout from the theme file, so the shipped theme keeps
    # the conventional right-hand order; `apply-profile.sh` derives a
    # `-LeftBtn` clone with CMH|O for the macOS-style layouts.
    layout = "O|HMC"
    (xf / "themerc").write_text(themerc(spec, layout))
    (base / "gtk-3.0" / "gtk.css").write_text(gtk_css(spec))
    (base / "gtk-3.0" / "gtk-dark.css").write_text(gtk_css(spec))
    (base / "gtk-4.0" / "gtk.css").write_text(gtk4_css(spec))
    (base / "index.theme").write_text(index_theme(spec, name, layout))
    return base


def png_to_xpm(path: Path) -> str:
    """Write a colour-true XPM of a rendered PNG.

    xfwm4 resolves ``.xpm`` before ``.png``, so the XPM has to look like the PNG —
    a black-only silhouette would repaint every light-theme button black. The
    artwork is flat-filled, so a small quantised palette reproduces it exactly.
    """
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    px = im.load()

    # count opaque colours on a 3-bit-per-channel grid
    hist: dict[tuple[int, int, int], int] = {}
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a >= 128:
                key = (r & 0xF8, g & 0xF8, b & 0xF8)
                hist[key] = hist.get(key, 0) + 1
    palette = [c for c, _ in sorted(hist.items(), key=lambda kv: -kv[1])][:48]

    symbols = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+/"
    sym = {c: symbols[i] for i, c in enumerate(palette)}
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 128:
                row.append(" ")
            else:
                row.append(sym.get((r & 0xF8, g & 0xF8, b & 0xF8), symbols[0]))
        rows.append('"' + "".join(row) + '"')

    colours = [f'"  c None"'] + [f'"{s} c #{c[0]:02x}{c[1]:02x}{c[2]:02x}"'
                                for c, s in sym.items()]
    return (f"/* XPM */\nstatic char *x[] = {{\n"
            f'"{w} {h} {len(palette) + 1} 1",\n'
            + ",\n".join(colours) + ",\n"
            + ",\n".join(rows) + "};\n")


REQUIRED = (["title-%d-%s.png" % (i, s) for i in range(1, 6) for s in ("active", "inactive")]
            + ["%s-%s.png" % (p, s) for p in ("left", "right", "bottom", "top-left",
                                             "top-right", "bottom-left", "bottom-right")
               for s in ("active", "inactive")]
            + ["%s-%s.png" % (b, st) for b in BUTTONS for st in STATES]
            + ["themerc", "gtk-3.0/gtk.css", "gtk-3.0/gtk-dark.css",
               "gtk-4.0/gtk.css", "index.theme"])


def rel_path(f: str) -> str:
    """Where a required file lives inside a theme directory."""
    if f == "index.theme" or f.startswith("gtk-"):
        return f
    return "xfwm4/" + f


def check() -> int:
    bad = 0
    for name in SPECS:
        base = THEMES / name
        missing = [f for f in REQUIRED if not (base / rel_path(f)).exists()]
        if missing:
            print(f"FAIL  {name}: missing {len(missing)} file(s): {missing[:4]}")
            bad += 1
        else:
            print(f"PASS  {name}: {len(REQUIRED)} files present")
    return 1 if bad else 0


def main() -> int:
    if "--check" in sys.argv:
        return check()
    for name, spec in SPECS.items():
        base = render_theme(name, spec)
        n = len(list((base / "xfwm4").iterdir()))
        print(f"rendered {name:24s} -> {base.relative_to(ROOT)} ({n} xfwm4 pieces)")
    return check()


if __name__ == "__main__":
    sys.exit(main())

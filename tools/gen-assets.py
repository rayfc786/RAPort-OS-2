#!/usr/bin/env python3
"""
RAPort OS - asset generator.

Produces, with zero third-party downloads:
  * assets/wallpapers/*.png         original "bloom" style wallpapers (16:9)
  * theme/RAPort-Win11/xfwm4/*.png  xfwm4 window-manager theme (Win11-like titlebars)
  * assets/branding/*.png|svg       RAPort OS logo
  * apps/powertools/raport-powertools.png  settings app icon

Run:  python3 tools/gen-assets.py
Requires: Pillow
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WP = os.path.join(ROOT, "assets", "wallpapers")
BR = os.path.join(ROOT, "assets", "branding")
XF = os.path.join(ROOT, "theme", "RAPort-Win11", "xfwm4")
APP = os.path.join(ROOT, "apps", "powertools")
for d in (WP, BR, XF, APP):
    os.makedirs(d, exist_ok=True)

W, H = 3840, 2160          # render at 4K, downscale for smooth gradients
SS = 2                     # supersample factor for petal layers


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def hx(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def vgrad(size, top, bottom):
    """Vertical gradient RGB image."""
    w, h = size
    img = Image.new("RGB", (1, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        t = t ** 1.02
        d.point((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img.resize(size, Image.BICUBIC)


def radial_glow(size, center, radius, color, strength=1.0):
    """Soft radial light."""
    w, h = size
    small = (max(2, w // 8), max(2, h // 8))
    img = Image.new("L", small, 0)
    d = ImageDraw.Draw(img)
    cx, cy = center[0] * small[0] / w, center[1] * small[1] / h
    r = radius * small[0] / w
    steps = 44
    for i in range(steps, 0, -1):
        t = i / steps
        val = int(255 * (1 - t) ** 2.4 * strength)
        d.ellipse([cx - r * t, cy - r * t * (small[1] / small[0]) * 0.85,
                   cx + r * t, cy + r * t * (small[1] / small[0]) * 0.85], fill=val)
    img = img.filter(ImageFilter.GaussianBlur(9)).resize(size, Image.BICUBIC)
    layer = Image.new("RGB", size, color)
    return layer, img


def petal_v2(length, width, c_in, c_out, blur, spec=0.55):
    """A smooth silk-ribbon petal: padded canvas, soft tips, specular sheen."""
    pad = int(width * 1.6)
    w = int(length) + pad * 2
    h = int(width) + pad * 2
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse([pad, pad, pad + length, pad + width], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(blur))

    # fade the two tips so petals melt into the field
    tips = Image.new("L", (w, 1), 0)
    for x in range(w):
        t = (x - pad) / max(1.0, length)
        t = min(1.0, max(0.0, t))
        v = math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.55
        tips.putpixel((x, 0), int(255 * v))
    tips = tips.resize((w, h), Image.BICUBIC)
    a = ImageChops.multiply(mask, tips)

    # colour: linear gradient along the petal, then a bright inner sheen
    col = Image.new("RGB", (w, 1))
    for x in range(w):
        t = min(1.0, max(0.0, (x - pad) / max(1.0, length)))
        t = t ** 0.85
        col.putpixel((x, 0), tuple(int(c_in[k] + (c_out[k] - c_in[k]) * t) for k in range(3)))
    col = col.resize((w, h), Image.BICUBIC).convert("RGBA")
    col.putalpha(a)

    # specular highlight streak along the upper edge
    hl = Image.new("L", (w, h), 0)
    dh = ImageDraw.Draw(hl)
    dh.ellipse([pad + length * 0.10, pad + width * 0.06,
                pad + length * 0.86, pad + width * 0.40], fill=255)
    hl = hl.filter(ImageFilter.GaussianBlur(blur * 1.5)).point(lambda v: int(v * spec))
    sheen = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    sheen.putalpha(hl)
    out = Image.alpha_composite(col, sheen)
    return out


def paste_rot(canvas, layer, center, angle):
    rot = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(rot, (int(center[0] - rot.width / 2),
                                 int(center[1] - rot.height / 2)))
    return canvas


def bloom_wallpaper(path, bg_top, bg_bottom, palettes, center_bias=(0.5, 0.5),
                    petals=7, length=0.66, width=0.20, spread=1.0,
                    warmth=1.0, glow_color=None, twist=1.0):
    base = vgrad((W, H), hx(bg_top), hx(bg_bottom)).convert("RGBA")
    cx, cy = W * center_bias[0], H * center_bias[1]

    # ambient atmosphere: two big soft lights
    for (gx, gy, gr, col, st) in ((cx, cy, W * 0.62, glow_color or palettes[0][0], 0.50 * warmth),
                                  (W * 0.12, H * 0.88, W * 0.40, palettes[1][0], 0.16 * warmth)):
        layer, m = radial_glow((W, H), (gx, gy), gr, hx(col), st)
        base = Image.composite(Image.blend(base.convert("RGB"), layer, 0.6).convert("RGBA"),
                               base, m)

    # petals
    for i in range(petals):
        c_in, c_out = palettes[i % len(palettes)]
        ang = (360.0 / petals) * i + 12 * twist
        pl = W * length * (0.82 + 0.20 * math.sin(i * 2.3 + 1.0))
        pw = H * width * (0.88 + 0.18 * math.cos(i * 1.9))
        p = petal_v2(pl / SS, pw / SS, hx(c_in), hx(c_out), blur=10 * SS)
        off = W * 0.045
        c = (cx + math.cos(math.radians(ang)) * off,
             cy + math.sin(math.radians(ang)) * off)
        base = paste_rot(base, p, c, ang)

    # luminous core
    core, m2 = radial_glow((W, H), (cx, cy), W * 0.20, hx(palettes[0][0]), 0.95)
    base = Image.composite(Image.blend(base.convert("RGB"), core, 0.45).convert("RGBA"),
                           base, m2)

    # gentle vignette so the panel and windows read well on top
    vig = Image.new("L", (W // 8, H // 8), 0)
    ImageDraw.Draw(vig).ellipse([-W // 30, -H // 30, W // 8 + W // 30, H // 8 + H // 30], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(30)).resize((W, H), Image.BICUBIC)
    dark = Image.new("RGB", (W, H), (1, 2, 6))
    base = Image.composite(base.convert("RGB"),
                           Image.blend(base.convert("RGB"), dark, 0.42).convert("RGB"), vig)

    out = base.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    out.save(path, optimize=True)
    print("wallpaper ->", os.path.relpath(path, ROOT), out.size)


# ----------------------------------------------------------------------------
# xfwm4 theme
# ----------------------------------------------------------------------------
TB = 38  # titlebar height


def rrect(size, radius, fill, outline=None, ow=1):
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=fill,
                        outline=outline, width=ow)
    return img


def xfwm4_buttons():
    """Win11-style caption buttons, full titlebar height, PNG + XPM.

    xfwm4 theme resolution differs between builds/distros; shipping both the
    PNG and the legacy XPM for every button state means the decoration renders
    whichever loader the WM was built with.
    """
    W, H = 34, 38
    accent_close = hx("#e81123")
    hover = (43, 43, 52)

    def glyph(kind, colour):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        w = 3
        cx, cy, r = W // 2, H // 2, 7
        if kind == "hide":
            d.line([(cx - r, cy), (cx + r, cy)], fill=colour, width=w)
        elif kind == "maximize":
            d.rectangle([cx - r, cy - r, cx + r, cy + r], outline=colour, width=w)
        elif kind == "maximize-toggled":
            d.rectangle([cx - r, cy - r + 2, cx + r - 3, cy + r], outline=colour, width=w)
            d.line([(cx - r + 3, cy - r - 1), (cx + r, cy - r - 1)], fill=colour, width=w)
            d.line([(cx + r, cy - r - 1), (cx + r, cy + r)], fill=colour, width=w)
        elif kind == "close":
            d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=colour, width=w)
            d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=colour, width=w)
        elif kind == "shade":
            d.polygon([(cx - r, cy + 3), (cx + r, cy + 3), (cx, cy - 4)], fill=colour)
        elif kind == "stick":
            d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], outline=colour, width=w)
        else:  # menu / app icon
            d.rounded_rectangle([cx - 6, cy - 6, cx + 6, cy + 6], radius=3, fill=colour)
        return img

    def render(kind, hover_colour=None):
        base = glyph(kind, (255, 255, 255, 240) if kind != "menu" else (255, 255, 255, 120))
        if hover_colour:
            bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(bg).rounded_rectangle([3, 3, W - 4, H - 4], radius=6,
                                                 fill=hover_colour + (255,))
            bg.alpha_composite(base)
            return bg
        return base

    def to_xpm(img, name, hot_colour=None):
        """Write a legacy XPM so old/alternate xfwm4 image loaders work too."""
        lines, rows = [], []
        for y in range(H):
            row = ""
            for x in range(W):
                r, g, b, a = img.getpixel((x, y))
                if a < 60:
                    row += " "
                elif hot_colour and abs(r - hot_colour[0]) < 40 and abs(g - hot_colour[1]) < 40 \
                        and abs(b - hot_colour[2]) < 40:
                    row += "."
                else:
                    row += "X"
            rows.append(row)
        body = "\n".join(f'"{r}",' for r in rows).rstrip(",")
        lines.append("/* XPM */")
        lines.append(f"static char * {name}[] = {{")
        lines.append(f'"{W} {H} 3 1",')
        lines.append('" \tc None",')
        lines.append('"X\tc #FFFFFF",')
        lines.append('".\tc #%02X%02X%02X",' % (hot_colour or (43, 43, 52)))
        lines.append(body)
        lines.append("};")
        return "\n".join(lines) + "\n"

    for kind in ("hide", "maximize", "maximize-toggled", "close", "menu", "shade", "stick"):
        hot = accent_close if kind == "close" else hover
        variants = {
            "active": render(kind),
            "inactive": render(kind),
            "prelight": render(kind, hot),
            "pressed": render(kind, hot),
            "active-prelight": render(kind, hot),
            "inactive-prelight": render(kind, hot),
            "active-pressed": render(kind, hot),
            "inactive-pressed": render(kind, hot),
        }
        for state, img in variants.items():
            img.save(os.path.join(XF, f"{kind}-{state}.png"))
            with open(os.path.join(XF, f"{kind}-{state}.xpm"), "w") as fh:
                fh.write(to_xpm(img, f"{kind}_{state}".replace("-", "_"),
                                hot if "-prelight" in f"-{state}" or state in ("prelight", "pressed",
                                "active-pressed", "inactive-pressed") else None))
    print("xfwm4 buttons ->", len([f for f in os.listdir(XF) if f.endswith(".xpm")]), "xpm +",
          len([f for f in os.listdir(XF) if f.endswith(".png")]), "png assets")


def xfwm4_assets():
    active_top, active_bot = hx("#2c2c34"), hx("#24242b")
    inactive_top, inactive_bot = hx("#212127"), hx("#1e1e24")
    accent = hx("#4f7cff")

    for state, (t, b) in {"active": (active_top, active_bot),
                          "inactive": (inactive_top, inactive_bot)}.items():
        # title segments (tiled horizontally by xfwm4)
        for n in range(1, 6):
            img = vgrad((48, TB), t, b).convert("RGBA")
            d = ImageDraw.Draw(img)
            d.line([(0, 0), (47, 0)], fill=(255, 255, 255, 26))
            if state == "active":
                d.line([(0, TB - 2), (47, TB - 2)], fill=accent + (0,) if False else accent + (0,))
            img.save(os.path.join(XF, f"title-{n}-{state}.png"))

        # rounded top corners
        tl = rrect((14, TB), 10, (255, 255, 255, 255), None)
        fill_tl = vgrad((14, TB), t, b).convert("RGBA")
        # flatten onto the frame colour: no alpha, so the decoration renders the
        # same with or without a compositor
        frame = Image.new("RGBA", (14, TB), hx("#1a1a20") + (255,))
        frame.paste(fill_tl, (0, 0), tl.split()[3])
        fill_tl = frame
        ImageDraw.Draw(fill_tl).line([(0, 0), (13, 0)], fill=(255, 255, 255, 26))
        fill_tl.save(os.path.join(XF, f"top-left-{state}.png"))
        fill_tr = fill_tl.transpose(Image.FLIP_LEFT_RIGHT)
        fill_tr.save(os.path.join(XF, f"top-right-{state}.png"))

        # side borders
        side = vgrad((3, 64), b, b).convert("RGBA")
        side.save(os.path.join(XF, f"left-{state}.png"))
        side.save(os.path.join(XF, f"right-{state}.png"))

        # bottom border with soft shadow
        bot = Image.new("RGBA", (64, 12), (0, 0, 0, 0))
        db = ImageDraw.Draw(bot)
        db.rectangle([0, 0, 63, 1], fill=hx("#1a1a20") + (255,))
        for y in range(2, 12):
            a = int(90 * (1 - (y - 2) / 10) ** 2)
            db.line([(0, y), (63, y)], fill=(0, 0, 0, a))
        bot.save(os.path.join(XF, f"bottom-{state}.png"))
        bl = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
        ImageDraw.Draw(bl).rectangle([0, 0, 11, 1], fill=hx("#1a1a20") + (255,))
        bl.save(os.path.join(XF, f"bottom-left-{state}.png"))
        bl.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(XF, f"bottom-right-{state}.png"))

    themerc = """# RAPort OS - Win11-like window decorations for xfwm4
active_text_color=#ffffff
active_text_shadow_color=#000000
active_text_shadow_delta_x=0
active_text_shadow_delta_y=1
inactive_text_color=#a8a8b4
inactive_text_shadow_color=#000000
inactive_text_shadow_delta_x=0
inactive_text_shadow_delta_y=1
title_shadow_active=false
title_shadow_inactive=false
title_vertical_offset_active=0
title_vertical_offset_inactive=0
title_horizontal_offset=0
button_offset=0
button_spacing=0
button_layout=O|HMC
maximized_offset=0
show_app_icon=false
"""
    open(os.path.join(XF, "themerc"), "w").write(themerc)
    print("xfwm4 theme ->", os.path.relpath(XF, ROOT))


# ----------------------------------------------------------------------------
# branding
# ----------------------------------------------------------------------------
def logo():
    """RAPort OS monogram: an R on a blue->navy rounded tile."""
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    grad = vgrad((S, S), hx("#4a76ff"), hx("#0a1533")).convert("RGBA")
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)

    # soft top-left highlight
    gloss = Image.new("L", (S, S), 0)
    ImageDraw.Draw(gloss).ellipse([-S * 0.35, -S * 0.55, S * 0.95, S * 0.45], fill=90)
    gloss = gloss.filter(ImageFilter.GaussianBlur(S * 0.05))
    gloss = ImageChops.multiply(gloss, mask)
    img.paste(Image.new("RGBA", (S, S), (255, 255, 255, 255)), (0, 0), gloss.point(lambda v: int(v * 0.35)))

    # letter R
    font = None
    for cand in ("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/google-noto/NotoSans-Bold.ttf"):
        if os.path.exists(cand):
            font = ImageFont.truetype(cand, int(S * 0.62))
            break
    if font is None:
        font = ImageFont.load_default()
    text = "R"
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((S - tw) / 2 - bbox[0], (S - th) / 2 - bbox[1] - S * 0.02), text,
           font=font, fill=(255, 255, 255, 250))

    # accent bar under the monogram
    d.rounded_rectangle([S * 0.36, S * 0.775, S * 0.64, S * 0.805], radius=S * 0.015,
                        fill=(120, 190, 255, 230))

    img.save(os.path.join(BR, "raport-logo.png"))
    img.resize((128, 128), Image.LANCZOS).save(os.path.join(APP, "raport-powertools.png"))
    img.resize((256, 256), Image.LANCZOS).save(os.path.join(BR, "raport-os-256.png"))
    img.resize((22, 22), Image.LANCZOS).save(os.path.join(BR, "raport-os-22.png"))
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#4a76ff"/><stop offset="1" stop-color="#0a1533"/>
  </linearGradient></defs>
  <rect width="64" height="64" rx="14" fill="url(#g)"/>
  <text x="32" y="45" font-family="DejaVu Sans, Noto Sans, sans-serif" font-size="42"
        font-weight="700" fill="#fff" text-anchor="middle">R</text>
  <rect x="23" y="50" width="18" height="2.4" rx="1.2" fill="#78beff"/>
</svg>"""
    open(os.path.join(BR, "raport-logo.svg"), "w").write(svg)
    print("branding ->", os.path.relpath(BR, ROOT))


def main():
    bloom_wallpaper(
        os.path.join(WP, "raport-bloom-light.png"),
        "#0b1230", "#04060e",
        [("#8fe6ff", "#1f3aa8"), ("#ff9ad8", "#54219e"), ("#9fb4ff", "#182a72"),
         ("#63e8d6", "#1d3f96"), ("#c9a8ff", "#231a63")],
        center_bias=(0.5, 0.47), petals=8, length=0.60, width=0.185)

    bloom_wallpaper(
        os.path.join(WP, "raport-bloom-dark.png"),
        "#06120f", "#03050a",
        [("#49e9b8", "#0b3550"), ("#7db0ff", "#10234a")],
        center_bias=(0.53, 0.49), petals=7, length=0.56, width=0.17,
        warmth=0.85, twist=-1.0)

    bloom_wallpaper(
        os.path.join(WP, "raport-bloom-red.png"),
        "#1c0a11", "#07040a",
        [("#ffb37a", "#8c1f36"), ("#ff7ea8", "#4d1029"), ("#ffd9a8", "#6d1f30")],
        center_bias=(0.5, 0.5), petals=7, length=0.54, width=0.175, warmth=1.05)

    # warm "dune" wallpaper that matches the RAPort Desert shell palette
    bloom_wallpaper(
        os.path.join(WP, "raport-dune.png"),
        "#efdcbe", "#c39a6c",
        [("#ffcf8a", "#c9781f"), ("#f0b25f", "#a35c12"), ("#ffe2ae", "#d18f30")],
        center_bias=(0.60, 0.56), petals=6, length=0.62, width=0.23,
        warmth=1.0, glow_color="#fff0d2", twist=0.6)

    xfwm4_assets()
    xfwm4_buttons()
    logo()
    print("done")


if __name__ == "__main__":
    main()

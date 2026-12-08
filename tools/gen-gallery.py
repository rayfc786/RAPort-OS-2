#!/usr/bin/env python3
"""Compose docs/gallery.png and docs/hero.png from the captured screenshots."""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "screenshots"
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

files = sorted(p for p in SHOTS.glob("*.png") if not p.name.startswith("00-"))
if not files:
    raise SystemExit("no screenshots found")

TW, TH, PAD, COLS = 640, 360, 18, 3
titles = {
    "01-desktop": "Desktop · Win11-class taskbar",
    "02-start-menu": "Start menu (Whisker)",
    "03-powertools-home": "PowerTools · System",
    "04-powertools-personalization": "PowerTools · Personalization",
    "05-powertools-apps": "PowerTools · Apps & Features",
    "06-powertools-enterprise": "PowerTools · Enterprise & Security",
    "07-thunar-files": "Thunar · Explorer-style files",
    "08-terminal": "RAPort Terminal",
    "09-taskmanager": "Task Manager",
    "10-app-finder": "App Finder (Win+R)",
    "11-window-snapping": "Win11 window snapping",
    "12-notification-center": "Notification centre",
    "13-light-mode": "Light shell mode",
    "14-powertools-layouts": "PowerTools · 12 desktop layouts",
    "15-layout-win10": "Layout · Windows-like",
    "16-layout-macos": "Layout · macOS (dock, buttons left)",
    "17-layout-ubuntu": "Layout · Ubuntu (top bar + left dock)",
    "18-desktop-final": "Desktop (final)",
}
rows = (len(files) + COLS - 1) // COLS
W = COLS * TW + (COLS + 1) * PAD
H = rows * (TH + 26) + (rows + 1) * PAD + 96

sheet = Image.new("RGB", (W, H), (10, 12, 18))
d = ImageDraw.Draw(sheet)


def font(size, bold=False):
    for p in ("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf" if bold else
              "/usr/share/fonts/dejavu/DejaVuSans.ttf",):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


d.text((PAD + 4, 26), "RAPort OS 2 — Fedora XFCE, Windows 11-class shell",
       font=font(34, True), fill=(240, 243, 250))
d.text((PAD + 4, 66), "captured headlessly on Xvfb in GitHub Actions", font=font(19),
       fill=(120, 160, 255))

for i, f in enumerate(files):
    r, c = divmod(i, COLS)
    x = PAD + c * (TW + PAD)
    y = 106 + PAD + r * (TH + 26 + PAD)
    try:
        im = Image.open(f).convert("RGB")
        im.thumbnail((TW, TH), Image.LANCZOS)
        sheet.paste(im, (x, y))
        d.rectangle([x - 1, y - 1, x + im.width, y + im.height], outline=(40, 46, 62))
    except Exception as e:
        print("skip", f, e)
        continue
    d.text((x + 2, y + TH + 4), titles.get(f.stem, f.stem), font=font(15),
           fill=(190, 196, 210))

sheet.save(DOCS / "gallery.png", optimize=True)
print("gallery ->", DOCS / "gallery.png", sheet.size)

# hero: first three shots in a strip
hero_files = [p for p in files if p.stem in titles][:3] or files[:3]
HW = 3 * 760 + 4 * 20
HH = 460
hero = Image.new("RGB", (HW, HH), (8, 9, 14))
for i, f in enumerate(hero_files):
    try:
        im = Image.open(f).convert("RGB")
        im.thumbnail((760, 420), Image.LANCZOS)
        hero.paste(im, (20 + i * 780, (HH - im.height) // 2))
    except Exception:
        pass
hero.save(DOCS / "hero.png", optimize=True)
print("hero ->", DOCS / "hero.png", hero.size)

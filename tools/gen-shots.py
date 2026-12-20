#!/usr/bin/env python3
"""Index the captured screenshots as *separate* files — no contact sheet.

Every surface of the shell is photographed by `scripts/capture-screenshots.sh` into its
own PNG (`screenshots/NN-name.png`). This script does not glue them together: it only
writes `docs/SHOTS.md`, one heading + one image per screenshot, so the documentation shows
18 independent pictures instead of one combined montage.

    tools/gen-shots.py            # regenerate docs/SHOTS.md from screenshots/
    tools/gen-shots.py --check    # fail if docs/SHOTS.md is out of date (CI gate)
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "screenshots"
DOCS = ROOT / "docs"

TITLES = {
    "01-desktop": "Desktop — Win11-class taskbar, original bloom wallpaper",
    "02-start-menu": "Start menu — `Super` opens Whisker",
    "03-powertools-home": "PowerTools — System overview",
    "04-powertools-personalization": "PowerTools — Personalization (themes, accents, wallpapers)",
    "05-powertools-apps": "PowerTools — Apps & Features (dnf catalogue)",
    "06-powertools-enterprise": "PowerTools — Enterprise & Security",
    "07-thunar-files": "Thunar — Explorer-style file manager",
    "08-terminal": "RAPort Terminal",
    "09-taskmanager": "Task Manager",
    "10-app-finder": "App Finder (`Super+R`)",
    "11-window-snapping": "Window snapping — `Super+Left/Right`",
    "12-notification-center": "Notification centre",
    "13-light-mode": "Light shell mode",
    "14-powertools-layouts": "PowerTools — 12 desktop layouts",
    "15-layout-win10": "Layout — Windows-like (bottom panel, buttons right)",
    "16-layout-macos": "Layout — macOS (top bar + centred dock, buttons left)",
    "17-layout-ubuntu": "Layout — Ubuntu (top bar + left dock)",
    "18-theme-desert": "Theme — RAPort Desert (warm sand, 12 px radius, amber accent)",
    "19-theme-sequoia": "Theme — RAPort Sequoia (dark glass, 16 px radius, traffic lights)",
    "20-desktop-final": "Desktop — final state of the captured session",
    "21-credits-about": "PowerTools · About — credits: RAPort OS first, then MiniOS / Zorin OS Pro / Winux Pro as inspiration",
}


def shots() -> list[Path]:
    return sorted(p for p in SHOTS.glob("*.png") if not p.name.startswith("00-"))


def render(files: list[Path]) -> str:
    lines = [
        "# RAPort OS — screenshot index (satu gambar per tampilan)",
        "",
        "Setiap tampilan disimpan sebagai **berkas PNG terpisah** di `screenshots/`.",
        "Tidak ada kontak sheet / montase: galeri gabungan sengaja dihapus supaya tiap",
        "gambar bisa dibuka, dibandingkan, dan dipakai sendiri-sendiri.",
        "",
        f"Total: **{len(files)}** gambar, semuanya diambil otomatis di GitHub Actions",
        "(XFCE di atas Xvfb, bukan mockup) — dari build RAPort OS terbaru, bukan gambar lama.",
        "",
        "**RAPort OS** — kredit utama. *Inspired by* **MiniOS** (RAM boot), **Zorin OS Pro**",
        "(layout & tampilan) dan **Winux Pro** (fitur & aplikasi Windows), di atas basis",
        "**Fedora**. Rincian: [CREDITS.md](CREDITS.md). Gambar terakhir memperlihatkan kredit",
        "itu di dalam sistem (PowerTools → About → Lineage).",
        "",
        "| # | Tampilan | Berkas |",
        "|---|---|---|",
    ]
    for i, f in enumerate(files, 1):
        lines.append(f"| {i} | {TITLES.get(f.stem, f.stem)} | [`screenshots/{f.name}`](../screenshots/{f.name}) |")
    lines.append("")
    lines.append("---")
    lines.append("")
    for i, f in enumerate(files, 1):
        lines += [
            f"## {i}. {TITLES.get(f.stem, f.stem)}",
            "",
            f"![{f.stem}](../screenshots/{f.name})",
            "",
        ]
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    files = shots()
    if not files:
        print("no screenshots found", file=sys.stderr)
        return 1
    out = DOCS / "SHOTS.md"
    body = render(files)
    if "--check" in sys.argv:
        old = out.read_text() if out.exists() else ""
        if old != body:
            print("FAIL  docs/SHOTS.md is stale — run tools/gen-shots.py")
            return 1
        print(f"PASS  docs/SHOTS.md lists {len(files)} separate screenshots")
        return 0
    out.write_text(body)
    print(f"index -> {out} ({len(files)} separate screenshots)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

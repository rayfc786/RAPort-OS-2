# Zorin OS 18.1 → RAPort OS 2 · feature extraction & cross-check


> Rincian per-fitur lengkap: **docs/FEATURE-CATALOG-ID.md** (bagian B).
Reference: **Zorin OS 18.1** (Ubuntu 24.04 LTS base, GNOME 46 for Core/Pro/Education,
Xfce 4.20 for Lite). Target: **Fedora + XFCE 4.20**.

## What we did, and what we deliberately did not do

Three kinds of "features" exist in a paid distribution, and they are not equal:

| Kind | Example | What RAPort OS 2 does |
|---|---|---|
| **Arrangement / behaviour** (a configuration, not protected expression) | the 8 "premium" layouts: centred Windows 11 panel, macOS top bar + dock, Ubuntu top bar + left dock, ChromeOS shelf, Cinnamon panel … | **Re-implemented from published specs** — `scripts/raport-layout.sh`, 12 presets, free for everyone |
| **Free open-source applications** | Kdenlive, GIMP, Inkscape, Blender, Ardour, Planify, Xournal++, Deskflow, Network Displays, KDE Connect | **Catalogued for one-click install** from Fedora/RPM Fusion/Flathub — these are FOSS, the paid edition only pre-installs them |
| **Proprietary artwork + paid service** | Zorin's abstract Pro wallpapers, phone/installation support, the Pro ISO itself | **Not copied.** Our own bloom artwork is rendered procedurally; support is community-based; nobody needs a licence key |

So the answer to "can everything be had without paying the $49 / $35?" is **yes for
functionality** — every premium layout is a set of panel/dock/menu parameters, and every
"Pro app" is free software from the same repositories. It is **no** for redistribution:
the paid ISO, its wallpapers and its installer are copyrighted, and third-party mirrors of
the Pro image (e.g. `hclcdev12/Zorin-OS-Pro`) are not a licence to use or redistribute
them. RAPort OS 2 therefore ships independently authored assets only.

## Layout parity

| # | Zorin OS 18.1 layout | Edition | RAPort preset name | How it is rebuilt |
|---|---|---|---|---|
| 1 | Windows-like | Core | `win10` | panel `p=8` full width, 44 px, whisker menu, buttons right |
| 2 | Touch | Core | `touch` | same panel at 62 px with 44 px icons |
| 3 | Windows List-like | Core | `winlist` | 40 px panel, `tasklist show-labels=true` |
| 4 | GNOME Shell-like | Core | `gnome` | top bar `p=11`, overview menu |
| 5 | **Windows 11-like** | **Pro** | `win11` (default) | centred floating panel `p=12;x=960`, 46 px, 46 % length |
| 6 | **macOS-like** | **Pro** | `macos` | 30 px top bar + centred dock (panel-2); a `RAPort-Win11-Dark-LeftBtn` theme with `CMH|O` ships for the left-side buttons (applies on the next session — xfwm4 does not hot-reload a decoration theme inside the headless CI session) |
| 7 | **Windows Classic-like** | **Pro** | `winclassic` | 34 px bottom panel, labelled tasklist |
| 8 | **ChromeOS-like** | **Pro** | `chromeos` | 56 % floating shelf, 48 px |
| 9 | **Compact panel** | **Pro** | `compact` | 32 % panel, 30 px, autohide |
| 10 | **Ubuntu-like** | **Pro** | `ubuntu` | top bar + **vertical left dock** (`panel-2 mode=1 p=5`) |
| 11 | **elementary OS-like** | **Pro** | `elementary` | top bar + 38 % centred dock |
| 12 | **Cinnamon-like** | **Pro** | `cinnamon` | 42 px full-width dark panel (custom `background-rgba`) |

All eight Pro layouts are present → **8/8**.

## Feature parity

| # | Zorin feature | Engine in Zorin | RAPort OS 2 implementation | Status |
|---|---|---|---|---|
| 1 | Zorin Appearance (layout/theme/font/panel tool) | GTK app + gsettings | **PowerTools → Layouts / Personalization** (GTK3, real xfconf backend) + `raport-layout` CLI | ✅ |
| 2 | Zorin Connect (phone link) | GSConnect fork | KDE Connect from Fedora repos (`kdeconnectd`), catalogued | 🔵 |
| 3 | Windows App Support (240+ installers) | Wine + app database | `wine` + Thunar "Run with Wine" action + Bottles in catalogue | ✅ |
| 4 | Built-in Windows-app database | proprietary list | extension→package hints in PowerTools (`features.json`, 33 entries) | ✅ |
| 5 | Creative suite (Kdenlive/GIMP/Inkscape/Blender/Ardour) | pre-installed | catalogue one-click (same upstream FOSS) | 🔵 |
| 6 | Productivity (Planify, Xournal++, Deskflow, Network Displays) | pre-installed | catalogue one-click | 🔵 |
| 7 | Tiling / Snap Assist | Tiling Shell extension | `xfwm4` snap + `xfce4-snap` helper (`Super+←/→/↑`) | ✅ |
| 8 | Jelly animations / desktop cube | GNOME extensions | not portable to a non-compositing WM | ⛔ |
| 9 | PPAs / Ubuntu base | apt | dnf + RPM Fusion + Flatpak equivalent | 🟡 |
| 10 | Software store | GNOME Software + Snap | dnfdragora/Flatpak + PowerTools catalogue | 🟡 |
| 11 | Discreet "Lite" edition on Xfce 4.20 | Zorin Lite | **RAPort OS 2 *is* the Xfce build** — every layout works on 4.20 | ✅ |
| 12 | Pro wallpapers | handpicked art | 3 original bloom wallpapers rendered by `tools/gen-assets.py` | 🟡 |
| 13 | Pro installation support | paid email support | documented troubleshooting + CI verification report | ⛔ |
| 14 | Upgrade between editions | Upgrade Zorin app | not applicable (single free edition, no tiers) | ⛔ |

Legend: ✅ native · 🟡 equivalent with a different engine · 🔵 one-click install from free
repositories · ⛔ not applicable / not portable.

## Licensing note (why the layouts are legal to rebuild)

Panel positions, dock placement, icon sizes and button sides are **functional
configuration**, not protected expression. What is protected is Zorin's *artwork*
(wallpapers, theme bitmaps) and their *ISO*; none of it is used here. Our themes are
generated from scratch (`tools/gen-assets.py`), and every application offered in the
catalogue is free software obtained from its own upstream repository.

## Verified in CI

The GitHub Actions run captures three layouts next to the default one, so the switcher
is proven end-to-end rather than described:

| Screenshot | Proves |
|---|---|
| `14-powertools-layouts.png` | the Layouts page renders all 12 presets with mini diagrams |
| `15-layout-win10.png` | bottom full-width panel, labelled/centred icons change with the preset |
| `16-layout-macos.png` | top bar + **centred floating dock** (second panel) appear |
| `17-layout-ubuntu.png` | top bar + **vertical left dock** appear |

Diagnostics in `_session.log`: `raport-layout: window manager theme: …`,
`xfwm4 pid A -> B`, and `LAYOUT-APPLY <preset>` from the GUI path.

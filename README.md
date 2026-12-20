# RAPort OS — the Winux-class Windows 11 shell, on Fedora XFCE

![build](https://github.com/rayfc786/RAPort-OS-2/actions/workflows/build.yml/badge.svg)
![base](https://img.shields.io/badge/base-Fedora%20XFCE-294172)
![shell](https://img.shields.io/badge/shell-XFCE%204.20-2284f2)
![editions](https://img.shields.io/badge/editions-Nano%20%C2%B7%20Air%20%C2%B7%20Pro-4f7cff)
![lineage](https://img.shields.io/badge/inspired%20by-MiniOS%20%C2%B7%20Zorin%20OS%20Pro%20%C2%B7%20Winux%20Pro-8b5cf6)
![base](https://img.shields.io/badge/boot-RAM%20%C2%B7%20hybrid%20%C2%B7%20disk-2ea043)

**RAPort OS** takes the feature set that makes [Winux](https://winux.is) feel like
Windows 11 — the taskbar, the Start menu, the window decorations, the PowerTools
settings app, Wine, OneDrive, the gaming stack — and rebuilds all of it for a
**Fedora XFCE spin**, with original artwork and a fully automated
**GitHub Actions + Xvfb** build that photographs the result on every push.

> **Lineage (credits).** RAPort OS is its own product; its design is *inspired by three
> distributions*: **MiniOS** (RAM boot), **Zorin OS Pro** (desktop layouts / Pro app set) and
> **Winux Pro** (Windows-app support / feature catalogue), on a **Fedora** base. Nothing is
> copied from them — no ISO, artwork or package set. Full attribution: **[docs/CREDITS.md](docs/CREDITS.md)**.
>
> Extracted feature-by-feature from Winux and cross-checked for XFCE feasibility:
> see **[docs/FEATURE-MATRIX.md](docs/FEATURE-MATRIX.md)** (26 features, 20 ported
> natively, 4 as one-click installs, 2 marked not-applicable with reasons).

---

## Three editions — one shell, three hardware targets

The product is **RAPort OS**. It ships as three named editions rendered from a single
matrix (`iso/versions.json`), each dimensioned for the laptop it runs on. Full table and
rationale: **[docs/VERSIONS.md](docs/VERSIONS.md)**.

| Edition | RAM | Boot mode | Features | ISO (built) | For |
|---|---|---|---|---|---|
| **RAPort OS Nano** | ≥ 2 GB (3 rec) | **whole system in RAM** (`rd.live.ram=1`) — MiniOS technique | 6 | **2.0 GB** | netbooks, 2 GB laptops, rescue USB |
| **RAPort OS Air** | ≥ 4 GB (6 rec) | hybrid: rootfs from media, session in RAM | 13 | **3.1 GB** | daily 4–6 GB laptops, dual-boot |
| **RAPort OS Pro** | ≥ 8 GB (16 rec) | disk install (btrfs + snapper) | 33 | **5.2 GB** | workstations, creative, enterprise |

Every edition keeps the **same RAPort OS UI** (Win11-inspired XFCE shell, 8 PowerTools
pages, 12 layouts) — only the feature set and the boot strategy change:

* **Nano** borrows MiniOS's SquashFS + tmpfs overlay approach on Fedora
  (`rd.live.ram=1 rd.live.overlay.overlayfs=1`, zram `ram/2` zstd) — see
  **[docs/RAM-BOOT.md](docs/RAM-BOOT.md)** for why it fits in 2 GB and what was *not*
  copied from the Debian tooling.
* **Air** adds the Winux *Free* set: Windows App Support (Wine), LibreOffice, codecs,
  phone link, OneDrive, Timeshift, firewall.
* **Pro** adds everything Winux Pro ($35) and Zorin Pro ($49) reserve for paying
  customers — creative suite, productivity, gaming stack, enterprise — for free.

**The three ISOs are already built by CI** — open the latest run under
[Actions](https://github.com/rayfc786/RAPort-OS-2/actions) and download
`raport-os-iso-nano` / `-air` / `-pro` (2.0 / 3.1 / 5.2 GB, each with `SHA256SUMS`).
They are hybrid BIOS+UEFI images: `dd` them to a USB stick or feed them to a VM. Details:
**[docs/VERSIONS.md](docs/VERSIONS.md) §5**.

Kickstarts are **generated**, never hand-edited:

```bash
python3 tools/build-iso.py --list                  # the matrix
python3 tools/build-iso.py --validate              # feature ids vs features.json
python3 tools/build-iso.py --render-all            # → iso/generated/raport-os-{nano,air,pro}.ks
python3 tools/extract-reference.py --all           # MiniOS clone + Winux/Zorin catalogue
```

Both commands run in CI on every push (`.github/workflows/build.yml`), so the extraction
and the three kickstarts are re-proved constantly rather than trusted.

---

## Shell gallery — every screenshot is a separate file

There is **no contact sheet and no montage**: each surface of the shell is its own PNG in
[`screenshots/`](screenshots), captured headlessly in GitHub Actions. Full list with
captions: **[docs/SHOTS.md](docs/SHOTS.md)**.

| | |
|---|---|
| ![desktop](screenshots/01-desktop.png) **01 · Desktop** — translucent taskbar, original bloom wallpaper | ![start](screenshots/02-start-menu.png) **02 · Start menu** — `Super` opens Whisker |
| ![powertools](screenshots/03-powertools-home.png) **03 · PowerTools** — System overview | ![personalization](screenshots/04-powertools-personalization.png) **04 · Personalization** — themes, accents, wallpaper |
| ![apps](screenshots/05-powertools-apps.png) **05 · Apps & Features** — dnf catalogue | ![enterprise](screenshots/06-powertools-enterprise.png) **06 · Enterprise & Security** |
| ![files](screenshots/07-thunar-files.png) **07 · Thunar** — Explorer-style files | ![terminal](screenshots/08-terminal.png) **08 · Terminal** |
| ![taskmanager](screenshots/09-taskmanager.png) **09 · Task Manager** | ![appfinder](screenshots/10-app-finder.png) **10 · App Finder** — `Super+R` |
| ![snapping](screenshots/11-window-snapping.png) **11 · Win11 snapping** — `Super+←/→` | ![notifications](screenshots/12-notification-center.png) **12 · Notification centre** |
| ![light](screenshots/13-light-mode.png) **13 · Light shell mode** | ![layouts](screenshots/14-powertools-layouts.png) **14 · PowerTools layouts** |
| ![win10](screenshots/15-layout-win10.png) **15 · Windows-like layout** | ![macos](screenshots/16-layout-macos.png) **16 · macOS layout** — top bar + dock, buttons left |
| ![ubuntu](screenshots/17-layout-ubuntu.png) **17 · Ubuntu layout** — top bar + left dock | ![desert](screenshots/18-theme-desert.png) **18 · RAPort Desert theme** — warm sand, amber accent |
| ![sequoia](screenshots/19-theme-sequoia.png) **19 · RAPort Sequoia theme** — dark glass, traffic lights | ![final](screenshots/20-desktop-final.png) **20 · Desktop, final state** |

| ![credits](screenshots/21-credits-about.png) **21 · About — credits** | the same credits shown inside the OS: RAPort OS first, then MiniOS / Zorin OS Pro / Winux Pro as inspiration |

*(Images are produced by the pipeline itself on every push — no mockups, no stitched
overview image, and the set is re-shot from the current build, so what you see is the
Firefox-only, three-edition RAPort OS in this commit. Full list: [docs/SHOTS.md](docs/SHOTS.md).)*

---

## What it ships

### 1. RAPort Win11 shell (native XFCE, no KDE)
* **Taskbar** — 46 px translucent panel, whisker Start, pinned Files / Terminal /
  PowerTools / Browser, grouped tasklist with accent underline, systray, volume,
  clock, show-desktop.
* **Window decorations** — original `RAPort-Win11` xfwm4 theme: 38 px titlebar,
  rounded corners, centred titles, Windows button order `min max close`.
* **GTK3 shell theme** — `RAPort-Win11` (light) and `RAPort-Win11-Dark` (default),
  Adwaita-based CSS: Mica-like chrome, 7–10 px radii, accent-tinted selection,
  Win11-style buttons, entries, menus, scrollbars **and a taskbar-specific block**.
* **Wallpapers** — three original 1080p "bloom"-style renders generated
  procedurally by `tools/gen-assets.py` (trademark-clean, redistributable).
* **Windows shortcuts** — `Super` Start · `Super+E` files · `Super+R` run ·
  `Super+I` settings · `Super+←/→` snap · `Super+↑/↓` maximise/restore ·
  `Super+D` show desktop · `Super+Q` close · `Super+Tab` switcher.

### 2. RAPort PowerTools — the Win11 Settings app, for XFCE
An 8-page GTK3 control centre (System, Personalization, **Layouts**, Device, Apps,
Gaming, Enterprise, About) that drives **real** subsystem calls
(`xfconf-query`, `dnf`, `pkexec`, `wmctrl`):

`System` · `Personalization` (shell mode, accent colours, wallpapers, taskbar
position) · `Device & Performance` (live `/proc` facts, tool launchers) ·
`Apps & Features` · `Gaming & Multimedia` · `Enterprise & Security` · `About`.

Feature status is not hardcoded: `scripts/verify-profile.sh` probes the system and
writes `/usr/share/raport-os/features-state.json`, which PowerTools renders as
`Installed / Available` chips.

### 3. Professional workstation layer
Wine + winetricks (with a **“Run with Wine”** right-click action in Thunar) ·
Flatpak/Flathub · OneDrive via rclone · Active Directory join (realmd/SSSD/adcli) ·
firewalld + GUI · Timeshift/restic/borg backups · Btrfs/ZFS tooling · Cockpit, SSH,
RDP, WireGuard · TPM2/FIDO2/smartcard · gaming stack (Steam, Heroic, MangoHud,
GameMode) — installed by tier:

```bash
sudo ./installer/install.sh --profile core        # shell only
sudo ./installer/install.sh --profile pro         # + wine, apps, gaming, codecs
sudo ./installer/install.sh --profile enterprise  # + AD, firewall, backups, remote
sudo ./installer/install.sh --list                # browse the catalogue
```

### 4. Respin pipeline
`iso/raport-os.ks` (Anaconda kickstart: EFI+BIOS, `@xfce-desktop`, RAPort `%post`,
LightDM Win11-style greeter) validated by the `iso-validate` job on every push.
Build instructions: **[docs/ISO-BUILD.md](docs/ISO-BUILD.md)**.

---

## How the build works (all in GitHub Actions)

```yaml
container: fedora:45                     # real Fedora, not a mock
→ installer/install-ci-deps.sh           # XFCE 4.20 stack + Xvfb + tooling
→ tools/gen-assets.py                    # wallpapers, xfwm4 PNGs, branding
→ scripts/apply-profile.sh --ci          # install theme + xfconf profile
→ scripts/verify-profile.sh              # gates + features-state.json + report
→ scripts/capture-screenshots.sh         # Xvfb :99 → xfce4-session → 14 shots
→ tools/gen-shots.py                     # docs/SHOTS.md (satu gambar per tampilan)
→ artifacts + auto-commit to screenshots/
```

The capture harness (`scripts/capture-screenshots.sh` + `capture-inner.sh`) starts
`Xvfb :99` at 1920×1080, opens a D-Bus session, waits for `xfce4-panel` to appear on
EWMH, applies wallpapers to the detected RandR outputs, then drives the desktop with
`wmctrl`/`xdotool` and photographs it with ImageMagick `import` (falling back to
`xfce4-screenshooter`). Diagnostics (`_session.log`, `_xvfb.log`) are uploaded on
failure so a broken theme is debuggable from the run page.

Local reproduction:

```bash
python3 tools/gen-assets.py
bash scripts/apply-profile.sh          # user-level install
bash scripts/verify-profile.sh
bash scripts/capture-screenshots.sh    # needs Xvfb + XFCE installed
```

## Layout

```
theme/      RAPort-Win11, RAPort-Win11-Dark (GTK3 CSS + xfwm4 assets)
config/     full xfconf desktop profile (panel, xfwm4, xsettings, shortcuts…)
apps/       PowerTools (GTK3) + features.json catalogue
scripts/    apply-profile · verify-profile · capture-screenshots · raport-win
tools/      gen-assets.py · gen-shots.py · build-iso.py · build-payload.sh · assemble-iso.sh
iso/        raport-os.ks (Fedora respin kickstart)
docs/       FEATURE-MATRIX · ARCHITECTURE · ISO-BUILD · VERIFY-REPORT
```

## Install / activate in one click

```bash
git clone https://github.com/rayfc786/RAPort-OS-2 && cd RAPort-OS-2
sudo ./installer/raport-full.sh          # everything: shell + all 33 feature packs
sudo ./installer/raport-full.sh --list   # what each profile installs, changes nothing
sudo ./installer/raport-full.sh --dry-run --profile creative
```

Profiles: `core` · `pro` · `creative` · `enterprise` · `full` (default). The same engine is
reachable from the desktop — **RAPort Full Setup** in the application menu, or
PowerTools → *Apps & Features* → **Activate everything** — and it is idempotent, so it can
be re-run at any time.

Packages come from Fedora, RPM Fusion and Flathub; the paid Winux Pro / Zorin OS Pro
images are neither downloaded nor redistributed. Full detail, mapping and troubleshooting:
**[docs/FULL-INSTALL.md](docs/FULL-INSTALL.md)**.

## Every feature of the reference editions, explained

Two paid-adjacent distributions are used as the reference: **Winux 11.25.12 LTS**
(Ubuntu + KDE, PowerTools Pro $35) and **Zorin OS 18.1 Pro** (GNOME + 8 premium layouts,
$49). Below is each marketed feature and how RAPort OS delivers it. The exhaustive,
numbered catalogue with a status and a proof for every row lives in
**[docs/FEATURE-CATALOG-ID.md](docs/FEATURE-CATALOG-ID.md)** (38 Winux + 30 Zorin entries).

Legend: ✅ native in this repository · 🔵 free software installed in one click ·
🟡 equivalent via a different engine · ⛔ not portable / not software.

**Winux — distribution & drivers.** Fedora base instead of Ubuntu (🟡, your target);
XFCE 4.20 rebuilt as a Windows 11 shell instead of KDE (🟡); NVIDIA drivers via
`raport-full --nvidia` (🔵); Mesa from RPM Fusion (🟡); legacy BIOS + EFI documented in
the kickstart (🟡); rolling Fedora kernel instead of a pinned 6.14 (🟡).

**Winux — shell & look.** Win11 themes are ours (`RAPort-Win11`, `-Dark`); PowerTools
ships dark/light skins with six accent colours (✅); Start menu, centred taskbar,
right-click menus and Explorer-style file manager are native (✅); the stock Microsoft
wallpapers are replaced by three procedurally rendered bloom wallpapers (✅); Konsole and
Dolphin analogues are the RAPort terminal profile and Thunar (✅); one-click switching
between Windows 10 / Windows 11 arrangements and light/dark (✅).

**Winux — applications.** OneDrive via rclone (🔵); Firefox only — Edge/Chrome not shipped (🟡); Thunderbird
(🔵); ONLYOFFICE plus LibreOffice (🔵); Microsoft Teams via Flatpak (🔵); Oracle Java
(`java-21-openjdk`, 🔵); 4K Video Downloader replaced by `yt-dlp` (🔵); HardInfo replaced by
`raport-fetch` and the PowerTools device page (✅); Office web-app shortcuts become
launcher entries (🔵); Python and Git pre-installed (✅).

**Winux — Pro tier ($35).** The paid unlock is a Windows-style Control Panel and extra
settings: **PowerTools is free here, all eight pages**, with a 33-entry feature catalogue
driving real `xfconf`/`dnf` backends (✅). The RedSand-style skins become PowerTools'
dark/light themes with accent colours (✅).

**Winux — platform & runtime.** Wine stable with a Thunar "Run with Wine" action (✅);
WinBoat/Docker-class Windows apps via Wine or Bottles sandboxes (🟡); Android apps through
Waydroid (🔵); native live wallpaper is documented as an `xwinwrap` + `mpv` recipe rather
than enabled by default (🟡); low hardware requirements are met because XFCE is lighter
than KDE (✅); ufw becomes firewalld (🔵); ZFS support via `zfs-fuse` + snapshots (🔵);
Active Directory login via realmd/sssd and the LightDM greeter (🔵); GPLv3 licensing,
same as the reference (✅).

**Zorin — Zorin Appearance.** One app that changes layout, theme, accent colour, fonts and
panel behaviour is reproduced twice: **PowerTools → Layouts** (GUI) and
**`raport-layout`** (CLI) (✅).

**Zorin — the twelve layouts.** The four free ones (`win10`, `touch`, `winlist`, `gnome`)
and **all eight paid ones** — `macos`, `win11`, `winclassic`, `chromeos`, `compact`,
`ubuntu`, `elementary`, `cinnamon` — are rebuilt from published arrangement specs, so the
"Pro" upgrade tier is included at no cost (✅).

**Zorin — design language.** Floating panel and rounded corners (✅); accent colours
including the 18.1 additions, dark/light and high-contrast palettes (✅); title-bar button
side switching via the shipped `…-LeftBtn` theme variant (✅); desktop-icon toggle and panel
autohide/size options (✅); custom hot corners via `xfce4-hotcorner-plugin` (🔵).

**Zorin — bundling (the paid "Pro" extras).** Every creative application is free software,
so the bundle is a one-click install instead of a licence: Kdenlive, GIMP, Inkscape,
Blender, Ardour (🔵). Same for the productivity set: Planify, Xournal++, Deskflow, Network
Displays (🔵). The exclusive Pro wallpapers are replaced by our own artwork (🟡).

**Zorin — system & store.** Zorin Connect's role is filled by KDE Connect (🔵); Windows App
Support is Wine plus the catalogue that recognises installers (✅); Snap Assist-style
tiling maps onto xfwm4 snapping with `Super+←/→/↑` (✅); the software store becomes
Flathub + `dnf`/`dnfdragora` (🟡); dual-boot menu and the in-place upgrade tool are
distribution-level features with no XFCE counterpart (⛔); installation support is a paid
service, replaced here by CI verification reports (⛔).

## Desktop layouts

`raport-layout` rearranges the entire desktop in one command — the same idea as Zorin
Appearance, rebuilt from published arrangement specs:

```bash
raport-layout                   # list the 12 presets + the active one
raport-layout macos             # top bar + dock, window buttons moved left
raport-layout ubuntu            # top bar + vertical left dock
raport-layout --reset           # back to the shipped Windows 11 arrangement
```

Presets: `win11` `win10` `winlist` `touch` `gnome` `macos` `winclassic` `chromeos`
`ubuntu` `elementary` `cinnamon` `compact` — all eight layouts that other distributions
sell as a "Pro" upgrade are included, free, on Xfce 4.20.

Layouts are rebuilt from published arrangement specs, not copied: see
[docs/FEATURE-MATRIX-ZORIN.md](docs/FEATURE-MATRIX-ZORIN.md) for the parity table and the
licensing reasoning (paid-tier functionality without paid-tier redistribution).

## Shell themes — all X11, all xfwm4

Four decoration + GTK families ship in `theme/`, every one generated by
`tools/gen-themes.py` (109 xfwm4 pieces as PNG **and** XPM, `themerc`, GTK3/GTK4 CSS):

| Theme | Look | Titlebar | Radius | Controls |
|---|---|---|---|---|
| `RAPort-Win11` / `RAPort-Win11-Dark` | Mica light & dark (default) | 38 px | 8 px | rounded squares, right |
| `RAPort-Desert` / `RAPort-Desert-Dark` | warm sand + amber accent (DESERT-OS-inspired) | 40 px | 12 px | rounded squares |
| `RAPort-Sequoia` / `RAPort-Sequoia-Light` | dark / light glass chrome, macOS traffic lights (Golden-Gate-inspired) | 44 px | 16 px | close · hide · maximize |

```bash
raport-layout desert          # RAPort Desert shell + top bar & dock
raport-layout sequoia         # RAPort Sequoia shell + menu bar & dock
raport-layout --theme sequoia-light    # shell theme only
python3 tools/gen-themes.py --check    # verify all four sets (CI gate)
```

No KDE/Plasma, no Wayland and no QML: the DESERT OS and Golden Gate looks were
re-implemented from scratch as plain xfwm4 decorations, and no artwork, QML or
configuration from either project is shipped. Details: [docs/THEMES.md](docs/THEMES.md).

## Verification status

Latest `verify-report.md` (regenerated and committed by CI on every push):
**32 passed · 0 failed · 2 warnings** — the warnings are optional packages that a
headless Fedora container does not need.

The pipeline also self-checks the parts that are easy to break silently:

| Probe | What it proves |
|---|---|
| `BTN-MATRIX` | which xfwm4 theme/layout actually paints caption buttons |
| `FRAME-PROBE` | the titlebar pixel colour matches `RAPort-Win11` (decorations loaded) |
| `WALLPAPER-PROBE` | background pixels match the shipped wallpaper (desktop painted) |
| `SHOT-OK / SHOT-FAIL` | every surface was actually captured (job fails under 5 shots) |
| `verify-profile.sh` | themes, xfconf profile, GTK CSS parses, PowerTools loads its catalogue |
| `tools/check-docs.py` | every number in README/reports matches the code (page count, catalogue size, screenshot count, layout list) |
| `LAYOUT-APPLY` | which layout preset was applied inside the captured session |

## Known limitations (documented, not hidden)

* **No backdrop blur / acrylic.** Xfwm4's compositor offers shadows and opacity only;
  the shell therefore ships solid Mica-style chrome instead of Win11 acrylic. The CI
  display is a 24-bit Xvfb, so compositing is disabled for deterministic captures.
* **No animated wallpaper.** `xfdesktop` has no live-wallpaper API; a documented
  `xwinwrap` + `mpv` recipe is provided instead of enabling it by default.
* **Caption buttons need XPM + full titlebar height.** xfwm4's loader resolves legacy
  `.xpm` first, so `tools/gen-assets.py` emits both formats — see
  [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
* **Light mode keeps the dark window frame.** xfwm4 paints the title text in a fixed
  colour, so the light shell switches GTK, the taskbar and app chrome; a fully light
  window frame needs per-theme title text colours (tracked as a follow-up).
* **Container screenshots have a small app set.** The Start menu lists what the build
  container installs (20 feature packages, not the full workstation tier).

## Credits — RAPort OS, inspired by three distributions

| | |
|---|---|
| **RAPort OS** | **main credit** — name, shell, theme, PowerTools, three editions, ISO build pipeline |
| **MiniOS** (GPL-2.0) | inspired the *RAM-boot* design: SquashFS + tmpfs overlay + `copy2ram` → `rd.live.ram=1` |
| **Zorin OS Pro** | inspired the 12 desktop layouts, the Appearance workflow and the "Pro" app set |
| **Winux Pro** | inspired Windows-app support, Office/OneDrive integration and the feature catalogue |
| **Fedora Linux** | the actual base: kernel, anaconda, dnf, SELinux, live-media tooling |

RAPort OS is **not affiliated with, sponsored by or endorsed by** Microsoft, Zorin Group,
the Winux authors or the MiniOS project. Windows is a trademark of Microsoft Corporation.
The credits are shipped *inside* the OS as well — PowerTools → About → *Lineage*, captured
as `screenshots/21-credits-about.png`. Details and the "what was / was not taken" table:
**[docs/CREDITS.md](docs/CREDITS.md)**.

## Legal

RAPort OS is an independent project. It ships **no** Microsoft, Canonical or Winux
artwork or binaries — wallpapers, decorations and icons are generated by
`tools/gen-assets.py`. "Windows" is a trademark of Microsoft Corporation; Winux is a
separate project by its own authors. Licensed **GPL-3.0-or-later**.

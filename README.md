# RAPort OS 2 — the Winux-class Windows 11 shell, on Fedora XFCE

![build](https://github.com/rayfc786/RAPort-OS-2/actions/workflows/build.yml/badge.svg)
![base](https://img.shields.io/badge/base-Fedora%20XFCE-294172)
![shell](https://img.shields.io/badge/shell-XFCE%204.20-2284f2)
![edition](https://img.shields.io/badge/edition-Professional%20Workstation-4f7cff)

**RAPort OS 2** takes the feature set that makes [Winux](https://winux.is) feel like
Windows 11 — the taskbar, the Start menu, the window decorations, the PowerTools
settings app, Wine, OneDrive, the gaming stack — and rebuilds all of it for a
**Fedora XFCE spin**, with original artwork and a fully automated
**GitHub Actions + Xvfb** build that photographs the result on every push.

> Extracted feature-by-feature from Winux and cross-checked for XFCE feasibility:
> see **[docs/FEATURE-MATRIX.md](docs/FEATURE-MATRIX.md)** (26 features, 20 ported
> natively, 4 as one-click installs, 2 marked not-applicable with reasons).

---

## Shell gallery (captured headlessly in GitHub Actions)

![RAPort OS 2 shell](docs/gallery.png)

| | |
|---|---|
| ![desktop](screenshots/01-desktop.png) **Desktop** — translucent taskbar, original bloom wallpaper | ![start](screenshots/02-start-menu.png) **Start menu** — Super opens Whisker |
| ![powertools](screenshots/03-powertools-home.png) **PowerTools** — System overview | ![personalization](screenshots/04-powertools-personalization.png) **Personalization** — themes, accents, wallpaper |
| ![apps](screenshots/05-powertools-apps.png) **Apps & Features** — dnf catalogue | ![enterprise](screenshots/06-powertools-enterprise.png) **Enterprise & Security** |
| ![files](screenshots/07-thunar-files.png) **Thunar** — Explorer-style | ![terminal](screenshots/08-terminal.png) **Terminal** |
| ![taskmanager](screenshots/09-taskmanager.png) **Task Manager** | ![snapping](screenshots/11-window-snapping.png) **Win11 snapping** — `Super+←/→` |

*(Images are produced by the pipeline itself — no mockups.)*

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
→ tools/gen-gallery.py                   # docs/gallery.png, docs/hero.png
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
tools/      gen-assets.py · gen-gallery.py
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

## Legal

RAPort OS 2 is an independent project. It ships **no** Microsoft, Canonical or Winux
artwork or binaries — wallpapers, decorations and icons are generated by
`tools/gen-assets.py`. "Windows" is a trademark of Microsoft Corporation; Winux is a
separate project by its own authors. Licensed **GPL-3.0-or-later**.

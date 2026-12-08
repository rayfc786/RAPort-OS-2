# RAPort OS 2 — architecture

```
┌──────────────────────────────────────────────────────────────────────────┐
│                        RAPort OS 2 (Fedora XFCE)                         │
├──────────────────────────────────────────────────────────────────────────┤
│ Shell layer      Xfce4-panel taskbar · whisker Start · xfwm4 decorations │
│                  RAPort-Win11 / -Dark GTK3 themes · bloom wallpapers      │
├──────────────────────────────────────────────────────────────────────────┤
│ Config layer     xfconf XML (panel, xfwm4, xsettings, shortcuts, thunar,  │
│                  notifyd, xfdesktop) → applied by scripts/apply-profile   │
├──────────────────────────────────────────────────────────────────────────┤
│ Control layer    RAPort PowerTools (GTK3) ── xfconf-query / dnf / pkexec  │
│                  raport-win (Win11 snapping) · raport-fetch (banner)      │
├──────────────────────────────────────────────────────────────────────────┤
│ Feature layer    Wine · Flatpak · rclone/OneDrive · AD/SSSD · firewalld   │
│                  Timeshift/restic · Cockpit · gaming stack                │
├──────────────────────────────────────────────────────────────────────────┤
│ Build layer      tools/gen-assets.py (artwork, xfwm4 assets, branding)    │
│                  GitHub Actions: Fedora container + Xvfb + XFCE session   │
└──────────────────────────────────────────────────────────────────────────┘
```

## Why Xvfb in CI

The shell is only "done" when it has been *seen* running. The build job boots a
genuine XFCE session (`xfce4-session` + `xfwm4` + `xfce4-panel`) on a 1920×1080
Xvfb display, waits for the panel to register with EWMH, then drives the desktop
with `wmctrl`/`xdotool` and photographs it with ImageMagick `import`. Every surface
(taskbar, Start menu, PowerTools pages, Thunar, terminal, snapping, notifications,
light mode) becomes a screenshot committed to `screenshots/`, so regressions in the
theme or xfconf profile are visible in the git diff.

## File map

| Path | Purpose |
|---|---|
| `theme/RAPort-Win11*` | GTK3 shell theme (Adwaita-based CSS override) + original xfwm4 decoration assets |
| `config/xfce4/xfconf/xfce-perchannel-xml/` | the entire desktop profile as data |
| `apps/powertools/` | PowerTools control centre + `features.json` catalogue |
| `scripts/apply-profile.sh` | idempotent installer (user or `--system`) |
| `scripts/verify-profile.sh` | completeness gate + `features-state.json` + report |
| `scripts/capture-screenshots.sh` | Xvfb harness (outer) / `capture-inner.sh` (session driver) |
| `scripts/raport-win` | Win11 window snapping / show-desktop / switcher |
| `tools/gen-assets.py` | procedural artwork (no third-party assets) |
| `iso/raport-os.ks` | Fedora respin kickstart |
| `.github/workflows/build.yml` | builds, verifies, screenshots, publishes |

## Decoration theming notes (learned the hard way)

`xfwm4` resolves decoration artwork per state (`title-1..5`, `top-left`, `bottom`,
`left`, `right`, plus `hide/maximize/close/menu` in `active`, `inactive`,
`prelight`, `pressed` variants). Two rules matter:

1. **Full titlebar height.** Caption-button images must be as tall as the titlebar
   (38 px here) or they are silently not painted.
2. **Ship XPM as well as PNG.** The Fedora build of xfwm4 resolves legacy `.xpm`
   artwork first; a theme directory that mixes a stock `.xpm` set with our `.png`
   set ends up drawing the stock (invisible-on-dark) glyphs. `gen-assets.py`
   therefore emits both formats for every button state, and `apply-profile.sh`
   installs the merged, complete set.

The pipeline verifies this visually: `capture-inner.sh` counts bright pixels at the
right end of a window titlebar (`BTN-MATRIX` diagnostics) plus a `FRAME-PROBE` of the
titlebar colour, so a broken decoration theme shows up in the CI log immediately.

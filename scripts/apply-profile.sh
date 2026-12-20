#!/usr/bin/env bash
# RAPort OS - apply the Win11-class shell profile to the current (or root) account.
#
#   scripts/apply-profile.sh            # user install (~/.themes, ~/.config, ~/.local)
#   sudo scripts/apply-profile.sh --system   # system-wide install (/usr/share, /usr/local/bin)
#
# Idempotent: safe to re-run, used by both CI and the ISO %post.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SYS=0
[[ "${1:-}" == "--system" || "${1:-}" == "--ci" ]] && SYS=1
[[ "$(id -u)" == "0" ]] && SYS=1

if [[ $SYS == 1 ]]; then
  THEMES=/usr/share/themes
  BG=/usr/share/backgrounds/raport
  PIXMAPS=/usr/share/pixmaps
  BIN=/usr/local/bin
  SHARE=/usr/share/raport-os
  APPS=/usr/share/applications
  XFCONF=/etc/xdg/xfce4/xfconf/xfce-perchannel-xml
else
  THEMES="$HOME/.themes"
  BG="$HOME/.local/share/backgrounds/raport"
  PIXMAPS="$HOME/.local/share/pixmaps"
  BIN="$HOME/.local/bin"
  SHARE="$HOME/.local/share/raport-os"
  APPS="$HOME/.local/share/applications"
  XFCONF="$HOME/.config/xfce4/xfconf/xfce-perchannel-xml"
fi

log() { printf '\033[38;5;69m[raport]\033[0m %s\n' "$*"; }
mkdir -p "$THEMES" "$BG" "$PIXMAPS" "$BIN" "$SHARE" "$APPS" "$XFCONF" \
         "$HOME/.config/gtk-3.0" "$HOME/.config/raport-os"

# --- 1. themes -------------------------------------------------------------
log "installing shell themes -> $THEMES"
# every theme directory in theme/ is shipped (Win11 + the Desert / Sequoia families)
for t in "$ROOT"/theme/*/; do
  [[ -d "$t" ]] || continue
  name="$(basename "$t")"
  rm -rf "$THEMES/$name"
  cp -a "$t" "$THEMES/$name"
  log "  theme: $name"
done

build_xfwm4_theme() { # $1 = theme dir that should get an xfwm4 subdir
  local dst="$1/xfwm4" stock=""
  mkdir -p "$dst"
  # xfwm4 is picky about decoration asset naming: start from a stock theme so
  # every expected file exists, then overlay our artwork + themerc on top.
  for t in /usr/share/themes/*/xfwm4; do
    [[ -d "$t" ]] || continue
    case "$t" in *RAPort*) continue ;; esac
    stock="$t"; break
  done
  if [[ -n "$stock" ]]; then
    log "  xfwm4 template: $stock"
    cp -a "$stock"/. "$dst"/ 2>/dev/null || true
    [[ -f "$stock/themerc" ]] && cp -f "$stock/themerc" "$dst/themerc"
  fi
  cp -a "$ROOT/theme/RAPort-Win11/xfwm4"/. "$dst"/                  # our PNGs win
  # xfwm4 resolves .xpm before .png; the stock XPM artwork would shadow our
  # caption buttons and title pieces, so keep the PNG-only set
  rm -f "$dst/README"
  cat "$ROOT/theme/RAPort-Win11/xfwm4/themerc" >> "$dst/themerc"     # our values win
}
# The Win11 family is drawn on top of a stock decoration set; the Desert and
# Sequoia families ship a complete xfwm4 set of their own (tools/gen-themes.py).
build_xfwm4_theme "$THEMES/RAPort-Win11"
build_xfwm4_theme "$THEMES/RAPort-Win11-Dark"

# macOS-style layouts want the window buttons on the left. xfwm4 takes
# button_layout from the THEME file (the xfconf key is overridden), and the
# installed theme directory is read-only for the desktop user, so ship the
# variant as its own theme and let `raport-layout` switch names.
for base in $(cd "$THEMES" && ls -d RAPort-* | grep -v -- '-LeftBtn$'); do
  [[ -d "$THEMES/$base/xfwm4" ]] || continue
  rm -rf "$THEMES/$base-LeftBtn"
  cp -a "$THEMES/$base" "$THEMES/$base-LeftBtn"
  if grep -q '^button_layout=' "$THEMES/$base-LeftBtn/xfwm4/themerc"; then
    sed -i 's|^button_layout=.*|button_layout=CMH\|O|' "$THEMES/$base-LeftBtn/xfwm4/themerc"
  else
    printf 'button_layout=CMH|O\n' >> "$THEMES/$base-LeftBtn/xfwm4/themerc"
  fi
  log "  left-button theme: $base-LeftBtn"
done

# --- 2. wallpapers ---------------------------------------------------------
log "installing wallpapers -> $BG"
cp -f "$ROOT"/assets/wallpapers/*.png "$BG"/

# --- 3. icons / branding ---------------------------------------------------
log "installing branding icons -> $PIXMAPS"
cp -f "$ROOT/assets/branding/raport-os-256.png" "$PIXMAPS/raport-os.png"
cp -f "$ROOT/apps/powertools/raport-powertools.png" "$PIXMAPS/raport-powertools.png"

# --- 4. PowerTools app + catalogue ----------------------------------------
log "installing PowerTools -> $SHARE"
install -m 0755 "$ROOT/apps/powertools/raport-powertools.py" "$SHARE/raport-powertools.py"
install -m 0755 "$ROOT/apps/powertools/raport-powertools"    "$BIN/raport-powertools"
install -m 0644 "$ROOT/apps/powertools/features.json"        "$SHARE/features.json"
install -m 0755 "$ROOT/scripts/raport-layout.sh" "$BIN/raport-layout"
install -m 0755 "$ROOT/installer/raport-full.sh" "$BIN/raport-full"
# NOTE: the catalogue is copied to $SHARE, never symlinked back into the checkout —
# rewriting a tracked file during an install would dirty the working tree.
install -m 0644 "$ROOT/apps/powertools/raport-powertools.desktop" "$APPS/"
for d in "$ROOT"/assets/apps/*.desktop; do install -m 0644 "$d" "$APPS/"; done
sed -i "s|^Icon=.*|Icon=$PIXMAPS/raport-powertools.png|" "$APPS/raport-powertools.desktop"
sed -i "s|^Icon=raport-powertools$|Icon=$PIXMAPS/raport-powertools.png|" "$APPS/raport-settings.desktop"

# --- 5. helper CLI tools ---------------------------------------------------
log "installing CLI helpers -> $BIN"
install -m 0755 "$ROOT/scripts/raport-win"   "$BIN/raport-win"
install -m 0755 "$ROOT/scripts/raport-fetch" "$BIN/raport-fetch"

# --- 6. xfconf profile -----------------------------------------------------
log "installing XFCE profile -> $XFCONF"
# Never stomp an existing desktop wallpaper choice on real upgrades
for f in "$ROOT"/config/xfce4/xfconf/xfce-perchannel-xml/*.xml; do
  base=$(basename "$f")
  if [[ $SYS == 0 && -f "$XFCONF/$base" ]]; then
    cp -f "$XFCONF/$base" "$XFCONF/$base.raport-bak"
  fi
  cp -f "$f" "$XFCONF/$base"
done
# rewrite absolute paths to the real install locations
sed -i "s|/usr/share/backgrounds/raport|$BG|g" "$XFCONF/xfce4-desktop.xml"
sed -i "s|/usr/share/pixmaps/raport-os.png|$PIXMAPS/raport-os.png|g" "$XFCONF/xfce4-panel.xml"

# --- 7. panel/taskbar tweaks that depend on host -------------------------
# keep panel height honest on small screens
if command -v xrandr >/dev/null 2>&1 && [[ -n "${DISPLAY:-}" ]]; then
  H=$(xrandr 2>/dev/null | awk '/current/{print $8}' | cut -d'x' -f2)
  if [[ -n "${H:-}" && "$H" -lt 900 ]]; then
    sed -i 's|<property name="size" type="uint" value="46"/>|<property name="size" type="uint" value="40"/>|' \
      "$XFCONF/xfce4-panel.xml"
  fi
fi

# --- 8. Thunar actions (Run with Wine / Open Terminal) --------------------
mkdir -p "$HOME/.config/Thunar"
cat > "$HOME/.config/Thunar/uca.xml" <<'UCA'
<?xml version="1.0" encoding="UTF-8"?>
<actions>
<action>
  <icon>wine</icon>
  <name>Run with Wine</name>
  <unique-id>raport-wine-001</unique-id>
  <command>wine %f</command>
  <description>Run this Windows executable with Wine</description>
  <patterns>*.exe;*.msi;*.bat</patterns>
  <image-files/>
  <audio-files/>
  <video-files/>
  <directories/>
  <other-files/>
</action>
<action>
  <icon>utilities-terminal</icon>
  <name>Open Terminal Here</name>
  <unique-id>raport-term-002</unique-id>
  <command>xfce4-terminal --working-directory=%f</command>
  <description>Open an XFCE terminal in this folder</description>
  <patterns>*</patterns>
  <directories/>
</action>
</actions>
UCA

# --- 9. session + gtk bits -------------------------------------------------
cat > "$HOME/.config/gtk-3.0/settings.ini" <<GTK
[Settings]
gtk-font-name=Noto Sans 10
gtk-theme-name=RAPort-Win11-Dark
gtk-icon-theme-name=Adwaita
gtk-cursor-theme-name=Adwaita
gtk-application-prefer-dark-theme=1
gtk-enable-animations=1
gtk-menu-images=1
GTK

if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database "$APPS" >/dev/null 2>&1 || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1 && [[ $SYS == 1 ]]; then
  gtk-update-icon-cache -f -t /usr/share/icons/hicolor >/dev/null 2>&1 || true
fi

log "profile applied (system=$SYS)"
log "  themes   : $THEMES/RAPort-Win11-Dark"
log "  PowerTools: $BIN/raport-powertools"
log "  shortcuts : Super = Start, Super+E files, Super+R run, Super+I settings, Super+Left/Right snap"

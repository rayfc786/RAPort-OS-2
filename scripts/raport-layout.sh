#!/usr/bin/env bash
# raport-layout - switch the whole RAPort desktop arrangement in one command.
#
#   raport-layout                 # list layouts, show the active one
#   raport-layout macos           # apply a layout
#   raport-layout --reset         # back to the shipped Windows 11 arrangement
#
# Layout presets are re-created from published desktop-arrangement specs (panel
# edge, centred or full width, dock, window-button side, menu, icon size). No
# third-party artwork or configuration files are copied: every preset is written
# from scratch against XFCE's own xfconf keys.
set -uo pipefail

STATE_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/raport-os"
STATE_FILE="$STATE_DIR/layout"
mkdir -p "$STATE_DIR" 2>/dev/null || true

say() { printf 'raport-layout: %s\n' "$*"; }

p() { # p <panel> <key> <type> <value>
  xfconf-query -c xfce4-panel -p "/panels/$1/$2" -n -t "$3" -s "$4" >/dev/null 2>&1 \
    || xfconf-query -c xfce4-panel -p "/panels/$1/$2" -s "$4" >/dev/null 2>&1
}

plug() { # plug <plugin-nr> <key> <type> <value>
  xfconf-query -c xfce4-panel -p "/plugins/$1/$2" -n -t "$3" -s "$4" >/dev/null 2>&1 \
    || xfconf-query -c xfce4-panel -p "/plugins/$1/$2" -s "$4" >/dev/null 2>&1
}

# The xfwm4 painting our windows runs as the desktop user, and its theme search path
# starts at that user's home. $HOME can differ when this script is driven from a
# root-owned CI harness, so resolve the real home directory instead of trusting it.
REAL_HOME="$(getent passwd "$(id -un)" 2>/dev/null | cut -d: -f6)"
[[ -n "${REAL_HOME:-}" ]] || REAL_HOME="$HOME"

buttons() { # buttons <xfwm4 layout string>  -> which side the window buttons sit on
  local lay="$1" name base src dst
  xfconf-query -c xfwm4 -p /general/button_layout -s "$lay" >/dev/null 2>&1 || true
  name="$(xfconf-query -c xfwm4 -p /general/theme 2>/dev/null)"
  [[ -n "$name" ]] || name=RAPort-Win11

  src=""
  for base in "$REAL_HOME/.themes" "$REAL_HOME/.local/share/themes" /usr/share/themes; do
    [[ -d "$base/$name/xfwm4" ]] && src="$base/$name"
  done
  if [[ -z "$src" ]]; then
    say "WARN theme '$name' not found; button layout left to xfconf only"
    return 0
  fi

  if [[ "$src" != "$REAL_HOME"* ]]; then           # /usr/share is read-only -> per-user copy
    dst="$REAL_HOME/.themes/$name"
    [[ -d "$dst/xfwm4" ]] || { mkdir -p "$REAL_HOME/.themes" 2>/dev/null || true
                               cp -a "$src" "$dst" 2>/dev/null || true; }
    [[ -d "$dst/xfwm4" ]] && src="$dst"
  fi

  if [[ -f "$src/xfwm4/themerc" ]]; then
    if grep -q '^button_layout=' "$src/xfwm4/themerc"; then
      sed -i "s|^button_layout=.*|button_layout=$lay|" "$src/xfwm4/themerc" 2>/dev/null \
        || say "WARN themerc not writable: $src/xfwm4/themerc"
    else
      printf 'button_layout=%s\n' "$lay" >> "$src/xfwm4/themerc" 2>/dev/null || true
    fi
    say "themerc $(grep -h '^button_layout=' "$src/xfwm4/themerc" 2>/dev/null | tail -1) @ $src"
  else
    say "WARN no themerc in $src"
  fi
}

restart_panel() { xfce4-panel -r >/dev/null 2>&1 || true; }

restart_wm() {
  local before after
  before=$(pgrep -x xfwm4 | head -1)
  ( xfwm4 --replace --daemon >/dev/null 2>&1 & )
  sleep 2
  after=$(pgrep -x xfwm4 | head -1)
  if [[ "$before" == "$after" ]]; then
    say "xfwm4 --replace did not take over; restarting the WM the hard way"
    pkill -x xfwm4 >/dev/null 2>&1 || true
    sleep 1
    ( xfwm4 --daemon >/dev/null 2>&1 & )
    sleep 2
  fi
  say "xfwm4 pid $before -> $(pgrep -x xfwm4 | head -1)"
}

# panel_1 <position> <mode> <length%> <length-adjust> <size> <autohide>
panel_1() {
  p panel-1 position        string "$1"
  p panel-1 mode            uint   "$2"
  p panel-1 length          uint   "$3"
  p panel-1 length-adjust   bool   "$4"
  p panel-1 size            uint   "$5"
  p panel-1 autohide-behavior uint "$6"
}

# dock <position> <mode> <length%> <size> <autohide>
#   autohide 2 = always hidden (no dock), 0 = always visible, 1 = intelligently
dock() {
  p panel-2 position          string "$1"
  p panel-2 mode              uint   "$2"
  p panel-2 length            uint   "$3"
  p panel-2 length-adjust     bool   false
  p panel-2 size              uint   "$4"
  p panel-2 autohide-behavior uint   "$5"
  p panel-2 disable-struts    bool   false
}

icons() { # icons <panel-icon-size> <tasklist-labels>
  plug 6 show-labels bool "$2"
  p panel-1 icon-size uint "$1"
}

list_layouts() {
  cat <<'EOF'
  win11        Windows 11-like    bottom, centred icons          (Pro-equivalent)
  win10        Windows-like       bottom, full width             (Core-equivalent)
  winlist      Windows List-like  bottom, window titles          (Core-equivalent)
  touch        Touch              bottom, extra-large targets    (Core-equivalent)
  gnome        GNOME Shell-like   top bar, overview menu         (Core-equivalent)
  macos        macOS-like         top bar + bottom dock, buttons left   (Pro)
  winclassic   Windows Classic    bottom, labelled, compact      (Pro)
  chromeos     ChromeOS-like      floating shelf, centred        (Pro)
  ubuntu       Ubuntu-like        top bar + left dock            (Pro)
  elementary   elementary OS-like top bar + centred dock         (Pro)
  cinnamon     Cinnamon-like      dark full-width bottom panel   (Pro)
  compact      Compact panel      small floating panel, autohide (Pro)
EOF
}

apply_layout() {
  local name="$1"
  case "$name" in
    win11)
      panel_1 "p=12;x=960;y=0" 0 46 false 46 0
      dock "p=12;x=960;y=0" 0 40 48 2
      icons 30 false
      buttons "O|HMC"
      plug 10 digital-layout uint 0
      ;;
    win10)
      panel_1 "p=8;x=0;y=0" 0 100 true 44 0
      dock "p=12;x=960;y=0" 0 40 48 2
      icons 28 false
      buttons "O|HMC"
      ;;
    winlist)
      panel_1 "p=8;x=0;y=0" 0 100 true 40 0
      dock "p=12;x=960;y=0" 0 40 48 2
      icons 26 true
      buttons "O|HMC"
      ;;
    touch)
      panel_1 "p=8;x=0;y=0" 0 100 true 62 0
      dock "p=12;x=960;y=0" 0 40 48 2
      icons 44 false
      buttons "O|HMC"
      ;;
    gnome)
      panel_1 "p=11;x=960;y=0" 0 100 true 36 0
      dock "p=12;x=960;y=0" 0 40 48 2
      icons 26 false
      buttons "O|HMC"
      ;;
    macos)
      panel_1 "p=11;x=960;y=0" 0 100 true 30 0
      dock "p=12;x=960;y=0" 0 42 58 0
      icons 22 false
      buttons "CMH|O"                      # traffic lights on the left
      ;;
    winclassic)
      panel_1 "p=8;x=0;y=0" 0 100 true 34 0
      dock "p=12;x=960;y=0" 0 40 48 2
      icons 22 true
      buttons "O|HMC"
      ;;
    chromeos)
      panel_1 "p=12;x=960;y=0" 0 56 false 48 0
      dock "p=12;x=960;y=0" 0 40 48 2
      icons 34 false
      buttons "O|HMC"
      ;;
    ubuntu)
      panel_1 "p=11;x=960;y=0" 0 100 true 32 0
      dock "p=5;x=0;y=540" 1 58 58 0       # vertical dock, left edge
      icons 24 false
      buttons "O|HMC"
      ;;
    elementary)
      panel_1 "p=11;x=960;y=0" 0 100 true 32 0
      dock "p=12;x=960;y=0" 0 38 56 0
      icons 24 false
      buttons "O|HMC"
      ;;
    cinnamon)
      panel_1 "p=8;x=0;y=0" 0 100 true 42 0
      dock "p=12;x=960;y=0" 0 40 48 2
      icons 30 false
      buttons "O|HMC"
      xfconf-query -c xfce4-panel -p /panels/panel-1/background-rgba \
        -t double -t double -t double -t double \
        -s 0.055 -s 0.059 -s 0.070 -s 0.96 >/dev/null 2>&1 || true
      ;;
    compact)
      panel_1 "p=12;x=960;y=0" 0 32 false 30 1
      dock "p=12;x=960;y=0" 0 40 48 2
      icons 20 false
      buttons "O|HMC"
      ;;
    *)
      say "unknown layout: $name"
      return 1
      ;;
  esac

  # every layout except cinnamon returns to the standard Mica-dark taskbar
  if [[ "$name" != "cinnamon" ]]; then
    xfconf-query -c xfce4-panel -p /panels/panel-1/background-rgba \
      -t double -t double -t double -t double \
      -s 0.070 -s 0.078 -s 0.110 -s 1.0 >/dev/null 2>&1 || true
  fi

  restart_panel
  sleep 1
  restart_wm
  sleep 2
  say "window buttons: $(xfconf-query -c xfwm4 -p /general/button_layout 2>/dev/null)"
  printf '%s\n' "$name" > "$STATE_FILE" 2>/dev/null || true
  say "layout '$name' applied"
}

case "${1:---list}" in
  ""|--list|-l|list) list_layouts; printf '\nactive: %s\n' "$(cat "$STATE_FILE" 2>/dev/null || echo win11)" ;;
  --reset) apply_layout win11 ;;
  -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//' ;;
  *) apply_layout "$1" ;;
esac

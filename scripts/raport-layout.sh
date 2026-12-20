#!/usr/bin/env bash
# raport-layout - switch the whole RAPort desktop arrangement in one command.
#
#   raport-layout                 # list layouts, show the active one
#   raport-layout macos           # apply a layout
#   raport-layout desert          # RAPort Desert shell theme + layout
#   raport-layout sequoia         # RAPort Sequoia shell theme + layout
#   raport-layout --theme desert-dark   # swap only the shell theme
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

buttons() { # buttons <layout string>  -> window buttons left or right
  # xfwm4 reads button_layout from the THEME file, and the installed theme is
  # read-only for the desktop user, so we switch between two pre-built themes:
  #   RAPort-Win11-Dark          (buttons right, O|HMC)
  #   RAPort-Win11-Dark-LeftBtn  (buttons left,  CMH|O)
  local lay="$1" cur base target other
  xfconf-query -c xfwm4 -p /general/button_layout -s "$lay" >/dev/null 2>&1 || true
  cur="$(xfconf-query -c xfwm4 -p /general/theme 2>/dev/null)"
  [[ -n "$cur" ]] || cur=RAPort-Win11-Dark
  base="${cur%-LeftBtn}"

  find_theme() { # does <name> exist in any of the user's search paths?
    local n="$1" b
    for b in "$REAL_HOME/.themes" "$REAL_HOME/.local/share/themes" /usr/share/themes; do
      [[ -d "$b/$n/xfwm4" ]] && { echo "$n"; return 0; }
    done
    return 1
  }

  case "$lay" in
    O\|*) target="$base" ;;
    *)     target="${base}-LeftBtn" ;;
  esac
  if ! find_theme "$target" >/dev/null; then
    say "WARN theme $target missing; keeping $cur"
    target="$cur"
  fi

  if [[ "$target" != "$cur" ]]; then
    xfconf-query -c xfwm4 -p /general/theme -s "$target" >/dev/null 2>&1 \
      || say "WARN could not switch to $target"
  fi
  say "window manager theme: $target (buttons $([[ "$target" == *LeftBtn ]] && echo left || echo right))"
}

# ---------------------------------------------------------------------------
# Shell themes (X11 / xfwm4 only)
#
#   RAPort-Win11[-Dark]         shipped default, Mica-like, 38 px titlebar
#   RAPort-Desert[-Dark]        DESERT-OS-inspired warm sand, 12 px radius
#   RAPort-Sequoia[-Light]      Golden-Gate-inspired dark glass, 16 px radius
#
# Every family also exists as "<name>-LeftBtn" (created by apply-profile.sh) for
# the layouts that put the window buttons on the left.
shell_theme() { # shell_theme <theme-name>  (without the -LeftBtn suffix)
  local want="$1" raw cur left=0
  raw="$(xfconf-query -c xfwm4 -p /general/theme 2>/dev/null)"
  cur="${raw%-LeftBtn}"
  [[ "$raw" == *-LeftBtn ]] && left=1
  [[ "$(xfconf-query -c xfwm4 -p /general/button_layout 2>/dev/null)" != O\|* ]] && left=1
  if [[ ! -d "$REAL_HOME/.themes/$want" && ! -d "/usr/share/themes/$want" \
        && ! -d "$REAL_HOME/.local/share/themes/$want" ]]; then
    say "WARN theme $want is not installed; keeping ${cur:-unknown}"
    return 1
  fi
  xfconf-query -c xsettings -p /Net/ThemeName -s "$want" >/dev/null 2>&1 || true
  # keep the current button side, the family switch must not move the buttons
  if [[ "$left" == 1 ]]; then
    xfconf-query -c xfwm4 -p /general/theme -s "$want-LeftBtn" >/dev/null 2>&1 || true
    xfconf-query -c xfwm4 -p /general/button_layout -s "CMH|O" >/dev/null 2>&1 || true
  else
    xfconf-query -c xfwm4 -p /general/theme -s "$want" >/dev/null 2>&1 || true
    xfconf-query -c xfwm4 -p /general/button_layout -s "O|HMC" >/dev/null 2>&1 || true
  fi
  say "shell theme: $want (xfwm4, X11)"
}

panel_bg() { # panel_bg <r> <g> <b> <a>   panel-1 background
  xfconf-query -c xfce4-panel -p /panels/panel-1/background-rgba \
    -t double -t double -t double -t double \
    -s "$1" -s "$2" -s "$3" -s "$4" >/dev/null 2>&1 || true
}

panel_bg2() { # panel_bg2 <r> <g> <b> <a>   dock (panel-2) background
  xfconf-query -c xfce4-panel -p /panels/panel-2/background-rgba \
    -t double -t double -t double -t double \
    -s "$1" -s "$2" -s "$3" -s "$4" >/dev/null 2>&1 || true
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
  desert       RAPort Desert      warm sand shell, top bar + dock      (theme)
  desert-dark  RAPort Desert Dark dark sand shell, top bar + dock      (theme)
  sequoia      RAPort Sequoia     dark glass shell, mac-style dock     (theme)
  sequoia-light RAPort Sequoia L  light glass shell, mac-style dock    (theme)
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
    desert|desert-dark)
      local want=RAPort-Desert
      [[ "$name" == desert-dark ]] && want=RAPort-Desert-Dark
      panel_1 "p=11;x=960;y=0" 0 100 true 34 0      # slim top bar
      dock "p=12;x=960;y=0" 0 46 62 0                # floating bottom dock
      icons 26 false
      shell_theme "$want"
      buttons "CMH|O"
      if [[ "$name" == desert-dark ]]; then
        panel_bg  0.141 0.122 0.098 0.94             # warm charcoal bar
        panel_bg2 0.169 0.145 0.117 0.88             # warm charcoal dock
      else
        panel_bg  0.980 0.965 0.933 0.96             # warm sand bar
        panel_bg2 0.949 0.925 0.878 0.84             # warm sand dock
      fi
      ;;
    sequoia|sequoia-light)
      local want=RAPort-Sequoia
      [[ "$name" == sequoia-light ]] && want=RAPort-Sequoia-Light
      panel_1 "p=11;x=960;y=0" 0 100 true 30 0       # menu bar
      dock "p=12;x=960;y=0" 0 44 62 0                # translucent dock
      icons 24 false
      shell_theme "$want"
      buttons "CMH|O"
      if [[ "$name" == sequoia-light ]]; then
        panel_bg  0.965 0.969 0.984 0.92
        panel_bg2 0.949 0.953 0.976 0.76             # light glass dock
      else
        panel_bg  0.114 0.122 0.145 0.90
        panel_bg2 0.145 0.153 0.180 0.72             # dark glass dock
      fi
      ;;
    *)
      say "unknown layout: $name"
      return 1
      ;;
  esac

  # every layout except the themed ones returns to the standard Mica-dark taskbar
  if [[ "$name" != "cinnamon" && "$name" != desert* && "$name" != sequoia* ]]; then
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
  --theme) # theme only, arrangement untouched
    case "${2:-}" in
      win11)        shell_theme RAPort-Win11 ;;
      win11-dark)   shell_theme RAPort-Win11-Dark ;;
      desert)       shell_theme RAPort-Desert ;;
      desert-dark)  shell_theme RAPort-Desert-Dark ;;
      sequoia)      shell_theme RAPort-Sequoia ;;
      sequoia-light) shell_theme RAPort-Sequoia-Light ;;
      *) say "unknown theme: ${2:-}"; say "one of: win11 win11-dark desert desert-dark sequoia sequoia-light"; exit 1 ;;
    esac
    restart_wm
    ;;
  -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//' ;;
  *) apply_layout "$1" ;;
esac

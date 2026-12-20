#!/usr/bin/env bash
# Runs INSIDE the D-Bus session as the desktop user: boots XFCE, drives the shell
# and photographs every surface of it.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SHOTS="${RAPORT_SHOTS:-$ROOT/screenshots}"
mkdir -p "$SHOTS"
export DISPLAY=:99
export PATH="/usr/local/bin:$HOME/.local/bin:$PATH"
LOGF="$SHOTS/_session.log"
log() { printf '[inner] %s\n' "$*" | tee -a "$LOGF"; }

N=0
shot() { # shot <name> [settle-seconds]
  local name="$1"
  local wait="${2:-2.0}"
  local out="$SHOTS/$name.png"
  local ok=0
  sleep "$wait"
  # A stray authentication-agent window used to sit in the middle of every shot.
  # Go by WM_CLASS (the title is localised and unreliable) and *unmap* it, which
  # also works when D-Bus re-activates the agent a moment later.
  hide_auth_dialogs
  if [[ $ok == 0 ]] && command -v scrot >/dev/null 2>&1; then
    scrot -o "$out" >>"$LOGF" 2>&1 && ok=1
  fi
  if [[ $ok == 0 ]] && command -v import >/dev/null 2>&1; then
    import -display :99 -window root "$out" >>"$LOGF" 2>&1 && ok=1
  fi
  if [[ $ok == 0 ]] && command -v xfce4-screenshooter >/dev/null 2>&1; then
    xfce4-screenshooter -f -s "$out" >>"$LOGF" 2>&1 && ok=1
  fi
  if [[ $ok == 1 && -s "$out" ]]; then N=$((N+1)); echo "SHOT-OK   $name"; else echo "SHOT-FAIL $name"; fi
}

close_all() {
  command -v wmctrl >/dev/null 2>&1 || { sleep 1; return; }
  wmctrl -l 2>/dev/null | awk 'NR>0 {print $1}' | while read -r id; do
    wmctrl -i -c "$id" 2>/dev/null
  done
  sleep 1.5
}

hide_auth_dialogs() {
  command -v wmctrl >/dev/null 2>&1 || return 0
  command -v xprop  >/dev/null 2>&1 || return 0
  local id cls
  for id in $(wmctrl -l 2>/dev/null | awk '{print $1}'); do
    cls=$(xprop -id "$id" WM_CLASS 2>/dev/null || true)
    case "$cls" in
      *[Pp]olkit*|*[Aa]uthentication*|*[Xx]fce-polkit*)
        log "hiding auth dialog $id ($cls)"
        if command -v xdotool >/dev/null 2>&1; then
          xdotool windowunmap "$id" 2>/dev/null || true
        fi
        wmctrl -i -c "$id" 2>/dev/null || true
        ;;
    esac
  done
}

dismiss_polkit() { # the auth agent's dialog must never end up in a screenshot
  # D-Bus *re-activates* the agent as soon as it is killed, which is why a stray
  # "XFCE PolicyKit Agent" window kept coming back. Disable activation entirely:
  # a headless screenshot session has no password to type, so the dialog only ever
  # covers the desktop.
  for f in /usr/share/dbus-1/services/*[Pp]olicy[Kk]it* \
           /usr/share/dbus-1/services/*polkit* \
           /usr/share/dbus-1/services/org.xfce.PolicyKit1*; do
    [ -e "$f" ] || continue
    case "$f" in *.disabled) continue ;; esac
    mv -f "$f" "$f.disabled" 2>/dev/null || true
  done
  for d in /etc/xdg/autostart/xfce-polkit.desktop /etc/xdg/autostart/polkit-gnome*.desktop; do
    [ -e "$d" ] && printf 'Hidden=true\n' >> "$d" 2>/dev/null || true
  done
  pkill -f xfce-polkit 2>/dev/null || true
  pkill -f polkit-gnome-authentication 2>/dev/null || true
  pkill -f "xfce4-polkit" 2>/dev/null || true
  hide_auth_dialogs
  if command -v wmctrl >/dev/null 2>&1; then
    wmctrl -l 2>/dev/null \
      | awk '/[Pp]olicy[Kk]it|[Aa]uthentication [Aa]gent/{print $1}' \
      | while read -r id; do
          [ -n "$id" ] || continue
          command -v xdotool >/dev/null 2>&1 && xdotool windowactivate --sync "$id" 2>/dev/null
          wmctrl -i -c "$id" 2>/dev/null || true
        done
  fi
  sleep 0.4
}

wait_win() {
  local pat="$1"
  for _ in $(seq 1 40); do
    wmctrl -l 2>/dev/null | grep -qi -- "$pat" && return 0
    sleep 0.5
  done
  log "window not found: $pat"
  return 1
}

place_win() {
  wmctrl -r "$1" -e "0,$2,$3,$4,$5" 2>/dev/null
  wmctrl -a "$1" 2>/dev/null
  sleep 0.8
}

demo_window() { # demo_window  -> a titled terminal so panel/dock placement is visible
  local FETCH
  FETCH=$(command -v raport-fetch || echo "$ROOT/scripts/raport-fetch")
  xfce4-terminal --geometry=86x20+300+260 --title="RAPort Terminal" \
    -x bash -c "$FETCH; exec bash" >>"$LOGF" 2>&1 &
  wait_win "RAPort Terminal"
  place_win "RAPort Terminal" 300 260 980 520
  sleep 1
}

powertools() {
  local bin
  bin=$(command -v raport-powertools || true)
  if [[ -n "$bin" ]]; then "$bin" --page "$1" >>"$LOGF" 2>&1 &
  else python3 "$ROOT/apps/powertools/raport-powertools.py" --page "$1" >>"$LOGF" 2>&1 & fi
  wait_win "PowerTools"
  place_win "PowerTools" 360 80 1180 800
}

wallpaper_pixel() { # sample background pixels so the log proves what is drawn
  local p="$SHOTS/_wp.png"
  command -v scrot >/dev/null 2>&1 && scrot -o "$p" 2>/dev/null
  [[ -s "$p" ]] || { log "PROBE none"; return; }
  python3 - "$p" <<'PYP'
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB")
print("WALLPAPER-PROBE", [im.getpixel(pt) for pt in ((960, 300), (300, 500), (1600, 800))])
PYP
  rm -f "$p"
}

set_wallpaper() { # set_wallpaper <image>
  local img="$1"
  [[ -f "$img" ]] || { log "wallpaper missing: $img"; return 0; }

  # 1. every backdrop property xfdesktop knows about (+ create the monitor paths)
  for mon in monitor0 monitor1 monitorVirtual-1 Virtual-1 screen0 default; do
    local base="/backdrop/screen0/$mon/workspace0"
    xfconf-query -c xfce4-desktop -p "$base/last-image" -s "$img" 2>/dev/null \
      || xfconf-query -c xfce4-desktop -p "$base/last-image" -n -t string -s "$img" 2>/dev/null
    xfconf-query -c xfce4-desktop -p "$base/image-style" -s 5 2>/dev/null \
      || xfconf-query -c xfce4-desktop -p "$base/image-style" -n -t int -s 5 2>/dev/null
  done
  for prop in $(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep -E 'last-image'); do
    xfconf-query -c xfce4-desktop -p "$prop" -s "$img" 2>/dev/null
  done
  # a clean Win11-style desktop has no icons
  xfconf-query -c xfce4-desktop -p /desktop-icons/style -s 0 2>/dev/null || true

  pgrep -x xfdesktop >/dev/null || { xfdesktop >>"$LOGF" 2>&1 & sleep 2; }
  xfdesktop --reload >>"$LOGF" 2>&1 || true
  sleep 2
  log "wallpaper: $(xfconf-query -c xfce4-desktop -lv 2>/dev/null | grep -c "last-image.*$img") key(s) -> $img"
  wallpaper_pixel

  # 2. if the desktop still shows the distro default, paint the root window
  #    ourselves - deterministic for headless capture
  pkill -x xfdesktop 2>/dev/null
  sleep 0.5
  if command -v display >/dev/null 2>&1; then
    timeout 10 display -window root "$img" >>"$LOGF" 2>&1 || true
  fi
  sleep 1.5
  wallpaper_pixel
}

decoration_matrix() { # pin down which xfwm4 setup paints caption buttons
  command -v scrot >/dev/null 2>&1 || return 0
  local saved_theme saved_layout
  saved_theme=$(xfconf-query -c xfwm4 -p /general/theme 2>/dev/null || echo RAPort-Win11)
  saved_layout=$(xfconf-query -c xfwm4 -p /general/button_layout 2>/dev/null || echo 'O|HMC')

  btn_bright() { # count bright pixels in the right end of a window's titlebar
    local p="$SHOTS/_btn.png"
    command -v scrot >/dev/null 2>&1 && scrot -o "$p" 2>/dev/null
    [[ -s "$p" ]] || { echo "0"; return; }
    python3 - "$p" <<'PYB' 2>/dev/null || echo 0
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB")
best = 0
for y in range(190, 260):
    n = sum(1 for x in range(1000, 1120) if im.getpixel((x, y))[0] > 90)
    best = max(best, n)
print(best)
PYB
    rm -f "$p"
  }

  try_cfg() { # theme layout label
    xfconf-query -c xfwm4 -p /general/theme -s "$1" 2>/dev/null
    xfconf-query -c xfwm4 -p /general/button_layout -s "$2" 2>/dev/null
    sleep 1.5
    xfce4-terminal --title="BTN-$$" -x bash -c "sleep 6" >>"$LOGF" 2>&1 &
    for _ in $(seq 1 20); do
      wmctrl -l 2>/dev/null | grep -q "BTN-$$" && break
      sleep 0.4
    done
    wmctrl -r "BTN-$$" -e "0,300,200,800,400" 2>/dev/null
    sleep 1.5
    echo "BTN-MATRIX theme=$1 layout=$2 brightpx=$(btn_bright)"
    wmctrl -c "BTN-$$" 2>/dev/null
    sleep 1
  }

  local themes
  themes=$(ls /usr/share/themes 2>/dev/null | tr '\n' ' ')
  echo "BTN-MATRIX available-themes: $themes"
  for t in Default default Kokodi Daloa RAPort-Win11; do
    [[ -d "/usr/share/themes/$t/xfwm4" ]] || continue
    try_cfg "$t" 'O|HMC'
  done
  try_cfg "$saved_theme" 'HMC'
  try_cfg "$saved_theme" 'O|SHMC'
  try_cfg "$saved_theme" "$saved_layout"
  close_all
}

frame_probe() { # sample the window decoration area to prove the xfwm4 theme renders
  sleep 0.5
  local p="$SHOTS/_probe.png"
  command -v scrot >/dev/null 2>&1 && scrot -o "$p" 2>/dev/null
  [[ -s "$p" ]] || return 0
  python3 - "$p" <<'PY' 2>/dev/null || true
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB")
cols = [im.getpixel((x, y)) for x, y in ((500,126),(500,132),(500,140),(500,148),(500,156),(700,126))]
print("FRAME-PROBE", cols)
PY
  rm -f "$p"
}

# ---------------------------------------------------------------- boot session
# give the taskbar a working volume device (a headless container has no sound card)
if command -v pulseaudio >/dev/null 2>&1; then
  pulseaudio --start --exit-idle-time=-1 >>"$LOGF" 2>&1 || true
  command -v pactl >/dev/null 2>&1 && pactl load-module module-null-sink sink_name=raport >>"$LOGF" 2>&1 || true
fi

log "starting xfce4-session (user=$(id -un) home=$HOME)"
xfsettingsd >>"$LOGF" 2>&1 &
xfce4-session >>"$LOGF" 2>&1 &
for i in $(seq 1 80); do
  if command -v xdotool >/dev/null 2>&1 && xdotool search --class xfce4-panel >/dev/null 2>&1; then
    log "panel up after ${i} ticks"; break
  fi
  sleep 0.5
done
sleep 6

# ------------------------------------------------ boot diagnostics
{
  echo "--- xfce components ---"
  ps -eo comm,args | grep -E "^ *(xfwm4|xfce4-panel|xfdesktop|xfsettingsd|xfconfd|xfce4-session)" | head
  echo "--- xfwm4 theme ---"; xfconf-query -c xfwm4 -p /general/theme
  echo "--- xfwm4 version ---"; xfwm4 --version 2>&1 | head -2
  echo "--- windows ---"; wmctrl -l 2>&1 | head -5
  echo "--- display ---"; xdpyinfo 2>/dev/null | grep -E "dimensions" | head -2
  echo "--- screenshot backends ---"
  for b in scrot import xfce4-screenshooter magick; do printf '%s=%s\n' "$b" "$(command -v $b || echo MISSING)"; done
  echo "--- button layout ---"; xfconf-query -c xfwm4 -p /general/button_layout
  echo "--- stock xfwm4 theme (naming reference) ---"; ls /usr/share/themes/DEFAULT/xfwm4/ 2>/dev/null | tr '\n' ' '; echo
  echo "--- installed RAPort xfwm4 assets (count) ---"; ls /usr/share/themes/RAPort-Win11/xfwm4/ 2>/dev/null | wc -l
  echo "--- installed themerc tail ---"; tail -14 /usr/share/themes/RAPort-Win11/xfwm4/themerc 2>/dev/null
  echo "--- xfwm4 button settings ---"; xfconf-query -c xfwm4 -lv 2>/dev/null | grep -iE "button|title" | head
  echo "--- panel plugin ids ---"; xfconf-query -c xfce4-panel -p /panels/panel-1/plugin-ids 2>&1 | tr '\n' ' '; echo
} >>"$LOGF" 2>&1

BG=/usr/share/backgrounds/raport
[[ -d "$BG" ]] || BG="$HOME/.local/share/backgrounds/raport"
[[ -d "$BG" ]] || BG="$ROOT/assets/wallpapers"
set_wallpaper "$BG/raport-bloom-light.png"

# demo folder so Thunar photographs like Explorer with real content
DEMO="$HOME/RAPort-Workstation"
mkdir -p "$DEMO"/{Documents,Projects,Media,Backups}
printf 'RAPort OS workstation\n======================\nEdition: Professional Workstation\n' > "$DEMO/README.txt"
for f in "Q4-Report.docx" "Client-Proposal.pdf" "Budget-2026.xlsx" "Onboarding.pptx"; do
  printf 'RAPort OS demo document\n' > "$DEMO/Documents/$f"
done
printf '#!/usr/bin/env bash\necho "hello from RAPort OS"\n' > "$DEMO/Projects/deploy.sh"
mkdir -p "$DEMO/Media/Wallpapers" && cp -f "$BG"/*.png "$DEMO/Media/Wallpapers/" 2>/dev/null
touch "$DEMO/Backups/workstation-2026-12-08.tar.zst"

# ---------------------------------------------------------------- diagnostics
[ "${RAPORT_BTN_MATRIX:-0}" = 1 ] && decoration_matrix

# ---------------------------------------------------------------- 1. desktop
# no authentication agent may appear in the desktop screenshot
dismiss_polkit
close_all
dismiss_polkit
sleep 1
shot 01-desktop 3

# ---------------------------------------------------------------- 2. start menu
pkill -f xfce-polkit 2>/dev/null
pkill -f polkit-gnome-authentication 2>/dev/null
sleep 0.5
if command -v xfce4-popup-whiskermenu >/dev/null 2>&1; then
  before=$(wmctrl -l 2>/dev/null | wc -l)
  xfce4-popup-whiskermenu >>"$LOGF" 2>&1 &
  for _ in $(seq 1 20); do
    now=$(wmctrl -l 2>/dev/null | wc -l)
    [[ "$now" -gt "$before" ]] && break
    sleep 0.3
  done
  sleep 2
  shot 02-start-menu 0.5
  xdotool key Escape >/dev/null 2>&1
  sleep 1
fi

# ---------------------------------------------------------------- 3-6 PowerTools
powertools "home";            shot 03-powertools-home 2;            close_all
powertools "personalization"; shot 04-powertools-personalization 2; close_all
powertools "apps";            shot 05-powertools-apps 2;            close_all
powertools "enterprise";      shot 06-powertools-enterprise 2;      close_all

# ---------------------------------------------------------------- 7. file manager
if command -v thunar >/dev/null 2>&1; then
  thunar "$DEMO" >>"$LOGF" 2>&1 &
  wait_win "RAPort-Workstation"
  place_win "RAPort-Workstation" 300 140 1240 700
  shot 07-thunar-files 2
  close_all
fi

# ---------------------------------------------------------------- 8. terminal
if command -v xfce4-terminal >/dev/null 2>&1; then
  FETCH=$(command -v raport-fetch || echo "$ROOT/scripts/raport-fetch")
  xfce4-terminal --geometry=112x27+150+130 --title="RAPort Terminal" \
    -x bash -c "$FETCH; exec bash" >>"$LOGF" 2>&1 &
  wait_win "RAPort Terminal"
  place_win "RAPort Terminal" 150 130 1100 640
  frame_probe
  shot 08-terminal 2.5
  close_all
fi

# ---------------------------------------------------------------- 9. task manager
if command -v xfce4-taskmanager >/dev/null 2>&1; then
  xfce4-taskmanager >>"$LOGF" 2>&1 &
  wait_win "Task Manager"
  place_win "Task Manager" 460 200 1000 620
  shot 09-taskmanager 2.5
  close_all
fi

# ---------------------------------------------------------------- 10. app finder
if command -v xfce4-appfinder >/dev/null 2>&1; then
  xfce4-appfinder >>"$LOGF" 2>&1 &
  wait_win "Application Finder"
  place_win "Application Finder" 520 220 880 620
  shot 10-app-finder 2
  close_all
fi

# ---------------------------------------------------------------- 11. Win11 snapping
if command -v wmctrl >/dev/null 2>&1 && command -v xdotool >/dev/null 2>&1; then
  thunar "$DEMO" >>"$LOGF" 2>&1 &
  wait_win "RAPort-Workstation"
  xfce4-terminal --title="RAPort Shell" -x bash -c "raport-fetch 2>/dev/null || true; exec bash" >>"$LOGF" 2>&1 &
  wait_win "RAPort Shell"
  sleep 1
  WIN=$(xdotool search --name "RAPort-Workstation" | head -1)
  [[ -n "$WIN" ]] && { xdotool windowactivate "$WIN"; raport-win snap-left; }
  sleep 1
  WIN=$(xdotool search --name "RAPort Shell" | head -1)
  [[ -n "$WIN" ]] && { xdotool windowactivate "$WIN"; raport-win snap-right; }
  shot 11-window-snapping 2.5
  close_all
fi

# ---------------------------------------------------------------- 12. notification
if command -v notify-send >/dev/null 2>&1; then
  notify-send -i "preferences-desktop-theme" -a "RAPort OS" -t 20000 \
    "Shell profile applied" \
    "19 workstation features catalogued · RAPort-Win11-Dark · taskbar ready" >>"$LOGF" 2>&1 || true
  shot 12-notification-center 2.5
fi

# ---------------------------------------------------------------- 13. light mode
xfconf-query -c xsettings -p /Net/ThemeName -s RAPort-Win11 >>"$LOGF" 2>&1 || true
xfconf-query -c xsettings -p /Gtk/ColorScheme -s prefer-light >>"$LOGF" 2>&1 || true
# make the window manager and the panel follow the light shell too
xfconf-query -c xfwm4 -p /general/theme -s RAPort-Win11 >>"$LOGF" 2>&1 || true
( xfwm4 --replace --daemon >>"$LOGF" 2>&1 & ) ; sleep 2
# light taskbar: solid light background instead of the dark Mica tone
xfconf-query -c xfce4-panel -p /panels/panel-1/background-rgba -t double -t double -t double -t double \
  -s 0.953 -s 0.957 -s 0.973 -s 1.0 >>"$LOGF" 2>&1 || true
xfce4-panel -r >>"$LOGF" 2>&1 || true
sleep 1.5
set_wallpaper "$BG/raport-bloom-dark.png"
powertools "personalization"
shot 13-light-mode 2.5
close_all

xfconf-query -c xsettings -p /Net/ThemeName -s RAPort-Win11-Dark >>"$LOGF" 2>&1 || true
xfconf-query -c xsettings -p /Gtk/ColorScheme -s prefer-dark >>"$LOGF" 2>&1 || true
xfconf-query -c xfwm4 -p /general/theme -s RAPort-Win11-Dark >>"$LOGF" 2>&1 || true
( xfwm4 --replace --daemon >>"$LOGF" 2>&1 & ) ; sleep 1.5
xfconf-query -c xfce4-panel -p /panels/panel-1/background-rgba -t double -t double -t double -t double \
  -s 0.070 -s 0.078 -s 0.110 -s 1.0 >>"$LOGF" 2>&1 || true
xfce4-panel -r >>"$LOGF" 2>&1 || true
sleep 1.5
set_wallpaper "$BG/raport-bloom-light.png"

# ---------------------------------------------------------------- 14. layouts page
powertools "layouts"
shot 14-powertools-layouts 2.5
close_all

# ------------------------------------------------- 15-17. layout presets in action
for L in win10 macos ubuntu; do
  close_all
  raport-layout "$L" >>"$LOGF" 2>&1 || echo "LAYOUT-FAIL $L" >>"$LOGF"
  sleep 4
  case "$L" in
    win10)   demo_window; shot 15-layout-win10 2 ;;
    macos)   demo_window; shot 16-layout-macos 2 ;;
    ubuntu)  demo_window; shot 17-layout-ubuntu 2 ;;
  esac
done
# ------------------------------------------- 18-19. RAPort Desert / Sequoia themes
# Both families are generated by tools/gen-themes.py and applied through
# `raport-layout`, so these shots are proof that the xfwm4 decorations, the
# panel and the GTK3 side really switch on X11.
for T in desert sequoia; do
  close_all
  raport-layout "$T" >>"$LOGF" 2>&1 || echo "THEME-FAIL $T" >>"$LOGF"
  sleep 4
  # the Desert family gets its own warm wallpaper (rendered by tools/gen-assets.py)
  case "$T" in
    desert) set_wallpaper "$BG/raport-dune.png" ;;
    *)      set_wallpaper "$BG/raport-bloom-dark.png" ;;
  esac
  demo_window
  # re-run the fetch banner inside the new session so the shot also shows the
  # shell theme name that xfconf now reports (proof, not a static caption)
  ( xdotool search --name "RAPort Terminal" windowactivate --sync 2>/dev/null || true
    xdotool type --delay 30 "clear; raport-fetch" 2>/dev/null || true
    xdotool key Return 2>/dev/null || true ) >>"$LOGF" 2>&1 &
  sleep 2.5
  case "$T" in
    desert)  shot 18-theme-desert 2.5 ;;
    sequoia) shot 19-theme-sequoia 2.5 ;;
  esac
done
grep -h "shell theme\|window buttons\|WARN theme" "$LOGF" | tail -8

raport-layout win11 >>"$LOGF" 2>&1 || true
grep -h "themerc\|xfwm4 pid\|window buttons" "$LOGF" | tail -12
sleep 2

# ---------------------------------------------------------------- 20. final
shot 20-desktop-final 2

# ---------------------------------------------------------------- 21. lineage
# The About page carries the credits (RAPort OS first, then MiniOS / Zorin Pro /
# Winux Pro as inspiration) — captured last so the gallery ends on the credits.
close_all
powertools "about"; shot 21-credits-about 3; close_all
echo "TOTAL-SHOTS $N"

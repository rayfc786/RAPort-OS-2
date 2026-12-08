#!/usr/bin/env bash
# Runs INSIDE the dbus session: boots XFCE, then drives and photographs the shell.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SHOTS="$ROOT/screenshots"
mkdir -p "$SHOTS"
export DISPLAY=:99
export PATH="$HOME/.local/bin:/usr/local/bin:$PATH"
LOGF="$SHOTS/_session.log"
log() { printf '[inner] %s\n' "$*" >>"$LOGF"; }

N=0
shot() { # shot <name> [settle-seconds]
  local name="$1"
  local wait="${2:-2.0}"
  local out="$SHOTS/$name.png"
  local ok=0
  sleep "$wait"
  # 1. ImageMagick legacy import (v6 / some v7 builds)
  if [[ $ok == 0 ]] && command -v import >/dev/null 2>&1; then
    import -display :99 -window root "$out" >>"$LOGF" 2>&1 && ok=1
  fi
  # 2. scrot (always present in the CI image)
  if [[ $ok == 0 ]] && command -v scrot >/dev/null 2>&1; then
    scrot -o "$out" >>"$LOGF" 2>&1 && ok=1
  fi
  # 3. xfce4-screenshooter (session-native)
  if [[ $ok == 0 ]] && command -v xfce4-screenshooter >/dev/null 2>&1; then
    xfce4-screenshooter -f -s "$out" >>"$LOGF" 2>&1 && ok=1
  fi
  # 4. xwd | magick
  if [[ $ok == 0 ]] && command -v xwd >/dev/null 2>&1 && command -v magick >/dev/null 2>&1; then
    xwd -root -silent -display :99 2>>"$LOGF" | magick xwd:- "$out" 2>>"$LOGF" && ok=1
  fi
  if [[ $ok == 1 && -s "$out" ]]; then N=$((N+1)); echo "SHOT-OK   $name"; else echo "SHOT-FAIL $name"; fi
}

close_all() {
  command -v wmctrl >/dev/null 2>&1 || { sleep 1; return; }
  wmctrl -l 2>/dev/null | awk 'NR>0 && $2!="N/A" {print $1}' | while read -r id; do
    wmctrl -i -c "$id" 2>/dev/null
  done
  sleep 1.5
}

wait_win() { # wait for a window whose title matches
  local pat="$1"
  for _ in $(seq 1 40); do
    wmctrl -l 2>/dev/null | grep -qi -- "$pat" && return 0
    sleep 0.5
  done
  return 1
}

place_win() { # place_win <title-regex> <x> <y> <w> <h>
  wmctrl -r "$1" -e "0,$2,$3,$4,$5" 2>/dev/null
  wmctrl -a "$1" 2>/dev/null
  sleep 0.8
}

powertools() { # powertools <page>
  local bin
  bin=$(command -v raport-powertools || true)
  if [[ -n "$bin" ]]; then "$bin" --page "$1" >>"$LOGF" 2>&1 &
  else python3 "$ROOT/apps/powertools/raport-powertools.py" --page "$1" >>"$LOGF" 2>&1 & fi
  wait_win "PowerTools" || log "Powertools page $1 did not appear"
  place_win "PowerTools" 400 130 1120 720
}

set_wallpaper() {
  for p in $(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep 'last-image'); do
    xfconf-query -c xfce4-desktop -p "$p" -s "$1" 2>/dev/null
  done
  xfdesktop --reload >/dev/null 2>&1 || true
}

# ---------------------------------------------------------------- boot session
log "starting xfce4-session"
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
  echo "--- xfce processes ---"; ps -eo comm,args | grep -Ei "xfce|xfwm|xfdesktop|dbus" | grep -v grep | head -20
  echo "--- panel on EWMH ---"; xdotool search --class xfce4-panel 2>&1 | head -5
  echo "--- windows ---"; wmctrl -l 2>&1 | head -10
  echo "--- display ---"; xdpyinfo 2>/dev/null | grep -E "dimensions|depth of root" | head -3
  echo "--- screenshot backends ---"
  for b in import scrot xfce4-screenshooter xwd magick; do
    printf '%s=%s\n' "$b" "$(command -v $b || echo MISSING)"
  done
  echo "--- xfconf panel keys ---"; xfconf-query -c xfce4-panel -l 2>&1 | head -25
} >>"$LOGF" 2>&1

BG=/usr/share/backgrounds/raport
[[ -d "$BG" ]] || BG="$HOME/.local/share/backgrounds/raport"
[[ -d "$BG" ]] || BG="$ROOT/assets/wallpapers"
set_wallpaper "$BG/raport-bloom-dark.png"

# a demo folder so Thunar photographs like Explorer with real content
DEMO="$HOME/RAPort-Workstation"
mkdir -p "$DEMO"/{Documents,Projects,Media,Backups}
printf 'RAPort OS 2 workstation\n======================\nProfile: Professional\n' > "$DEMO/README.txt"
for f in "Q4-Report.docx" "Client-Proposal.pdf" "Budget-2026.xlsx" "Onboarding.pptx"; do
  printf 'RAPort OS 2 demo document\n' > "$DEMO/Documents/$f"
done
printf '#!/usr/bin/env bash\necho "hello from RAPort OS 2"\n' > "$DEMO/Projects/deploy.sh"
mkdir -p "$DEMO/Media/Wallpapers" && cp -f "$BG"/*.png "$DEMO/Media/Wallpapers/" 2>/dev/null
touch "$DEMO/Backups/workstation-2026-12-08.tar.zst"

# ---------------------------------------------------------------- 1. desktop
close_all
shot 01-desktop 3

# ---------------------------------------------------------------- 2. start menu
if command -v xfce4-popup-whiskermenu >/dev/null 2>&1; then
  xfce4-popup-whiskermenu >>"$LOGF" 2>&1 &
  sleep 3
  shot 02-start-menu 1
  xdotool key Escape >/dev/null 2>&1
  sleep 1
else
  log "whiskermenu popup helper missing"
fi

# ---------------------------------------------------------------- 3-6 PowerTools
powertools "home";            shot 03-powertools-home 1.5;           close_all
powertools "personalization"; shot 04-powertools-personalization 1.5; close_all
powertools "apps";            shot 05-powertools-apps 1.5;           close_all
powertools "enterprise";      shot 06-powertools-enterprise 1.5;     close_all

# ---------------------------------------------------------------- 7. file manager
if command -v thunar >/dev/null 2>&1; then
  thunar "$DEMO" >>"$LOGF" 2>&1 &
  wait_win "RAPort-Workstation" || wait_win "Thunar"
  place_win "RAPort-Workstation" 300 150 1240 700
  shot 07-thunar-files 2
  close_all
fi

# ---------------------------------------------------------------- 8. terminal
if command -v xfce4-terminal >/dev/null 2>&1; then
  FETCH=$(command -v raport-fetch || echo "$ROOT/scripts/raport-fetch")
  xfce4-terminal --geometry=112x27+120+120 --title="RAPort Terminal" \
    -x bash -c "$FETCH; exec bash" >>"$LOGF" 2>&1 &
  wait_win "RAPort Terminal"
  place_win "RAPort Terminal" 150 130 1100 640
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
  xfce4-terminal --geometry=90x24+0+0 --title="RAPort Shell" -x bash -c "raport-fetch 2>/dev/null || true; exec bash" >>"$LOGF" 2>&1 &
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
  notify-send -i "$BG/../pixmaps/raport-os.png" -a "RAPort OS 2" \
    -t 20000 "Shell profile applied" \
    "19 workstation features catalogued · RAPort-Win11-Dark · taskbar ready" >>"$LOGF" 2>&1 || true
  if command -v xfce4-notifyd >/dev/null 2>&1; then
    xfce4-notifyd >>"$LOGF" 2>&1 &
    sleep 1
    notify-send -i "preferences-desktop-theme" -a "RAPort OS 2" -t 20000 \
      "Shell profile applied" "19 workstation features catalogued · RAPort-Win11-Dark" >>"$LOGF" 2>&1 || true
  fi
  shot 12-notification-center 2.5
fi

# ---------------------------------------------------------------- 13. light mode
xfconf-query -c xsettings -p /Net/ThemeName -s RAPort-Win11 >>"$LOGF" 2>&1 || true
xfconf-query -c xsettings -p /Gtk/ColorScheme -s prefer-light >>"$LOGF" 2>&1 || true
set_wallpaper "$BG/raport-bloom-light.png"
sleep 2
powertools "personalization"
shot 13-light-mode 2.5
close_all

# restore dark profile
xfconf-query -c xsettings -p /Net/ThemeName -s RAPort-Win11-Dark >>"$LOGF" 2>&1 || true
xfconf-query -c xsettings -p /Gtk/ColorScheme -s prefer-dark >>"$LOGF" 2>&1 || true
set_wallpaper "$BG/raport-bloom-dark.png"

# ---------------------------------------------------------------- 14. dock/panel close-up
shot 14-desktop-final 2

echo "TOTAL-SHOTS $N"

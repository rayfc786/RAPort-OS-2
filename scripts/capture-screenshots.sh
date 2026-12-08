#!/usr/bin/env bash
# RAPort OS 2 - headless screenshot pipeline (outer harness).
#
# Starts Xvfb, then boots a *real* XFCE session as an unprivileged desktop user
# inside a private D-Bus session, lets capture-inner.sh drive + photograph the
# shell, and finally collects the PNGs into the repository.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$ROOT/screenshots"
SHOTDIR="${RAPORT_SHOTS:-/tmp/raport-shots}"
mkdir -p "$OUT" "$SHOTDIR"

export DISPLAY=:99
export LANG=C.UTF-8
export NO_AT_BRIDGE=1
export GDK_BACKEND=x11

echo "== starting Xvfb :99 (1920x1080x24) =="
pkill -f "Xvfb :99" 2>/dev/null || true
sleep 1
Xvfb :99 -screen 0 1920x1080x24 -nolisten tcp -ac +extension GLX +render -noreset \
  >"$OUT/_xvfb.log" 2>&1 &
XVFB_PID=$!
for i in $(seq 1 30); do
  if command -v xdpyinfo >/dev/null 2>&1; then
    xdpyinfo -display :99 >/dev/null 2>&1 && break
  else
    [[ -e /tmp/.X11-unix/X99 ]] && break
  fi
  sleep 0.5
done
echo "Xvfb pid=$XVFB_PID display=:99"

# ---- capture-only: xfdesktop keeps re-applying the distro default behind our
# backdrop, so mask it and paint the root window ourselves (see set_wallpaper)
if [[ "$(id -u)" == 0 && -x /usr/bin/xfdesktop ]]; then
  mv -f /usr/bin/xfdesktop /usr/bin/xfdesktop.capture-disabled 2>/dev/null || true
  echo "xfdesktop masked for deterministic backdrops"
fi
rm -f /etc/xdg/autostart/xfdesktop.desktop 2>/dev/null || true

# ---- unprivileged desktop user (a real desktop never runs as root) --------
DESKTOP_USER="${RAPORT_USER:-raport}"
RUNCMD=(nohup)
if [[ "$(id -u)" == 0 ]]; then
  id "$DESKTOP_USER" >/dev/null 2>&1 || useradd -m -s /bin/bash "$DESKTOP_USER" 2>/dev/null || true
  install -d -o "$DESKTOP_USER" -g "$DESKTOP_USER" -m 700 /tmp/raport-runtime 2>/dev/null || true
  chmod 777 "$SHOTDIR" 2>/dev/null || true
  # the profile may have been installed by root, but xfwm4/GTK run as the desktop
  # user and must be able to rewrite their own theme files (button_layout, themerc)
  for d in "/home/$DESKTOP_USER/.themes" "/home/$DESKTOP_USER/.config" \
           "/home/$DESKTOP_USER/.local" "/home/$DESKTOP_USER/.cache"; do
    [[ -e "$d" ]] && chown -R "$DESKTOP_USER:$DESKTOP_USER" "$d" 2>/dev/null || true
  done
fi

echo "== launching D-Bus session + XFCE as ${DESKTOP_USER} =="
if id "$DESKTOP_USER" >/dev/null 2>&1 && [[ "$(id -u)" == 0 ]]; then
  su - "$DESKTOP_USER" -c "DISPLAY=:99 \
    XDG_RUNTIME_DIR=/tmp/raport-runtime \
    RAPORT_SHOTS='$SHOTDIR' \
    LANG=C.UTF-8 NO_AT_BRIDGE=1 \
    PATH=/usr/local/bin:/usr/bin:/bin \
    dbus-run-session -- bash '$ROOT/scripts/capture-inner.sh'" 2>&1 | tee "$OUT/_session.log"
else
  XDG_RUNTIME_DIR=/tmp/raport-runtime RAPORT_SHOTS="$SHOTDIR" \
    dbus-run-session -- bash "$ROOT/scripts/capture-inner.sh" 2>&1 | tee "$OUT/_session.log"
fi

cp -f "$SHOTDIR"/*.png "$OUT"/ 2>/dev/null || true
# the inner session wrote its own diagnostics file - keep it for the run page
cat "$SHOTDIR/_session.log" 2>/dev/null >> "$OUT/_session.log" || true
kill "$XVFB_PID" 2>/dev/null || true
shots=$(find "$OUT" -maxdepth 1 -name '*.png' | wc -l)
echo "== captured $shots screenshots =="
find "$OUT" -maxdepth 1 -name '*.png' -printf '%f %s bytes\n' | sort
grep -E '^(SHOT-OK|SHOT-FAIL|TOTAL-SHOTS|FRAME-PROBE|WALLPAPER)' "$OUT/_session.log" 2>/dev/null | tail -25
[[ "$shots" -ge 5 ]] || { echo "ERROR: too few screenshots"; exit 1; }
exit 0

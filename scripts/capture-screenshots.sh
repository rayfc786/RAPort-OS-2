#!/usr/bin/env bash
# RAPort OS 2 - headless screenshot pipeline.
# Boots a real XFCE session on Xvfb with the RAPort profile applied and captures
# every surface of the shell. Runs identically in GitHub Actions and locally.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SHOTS="$ROOT/screenshots"
mkdir -p "$SHOTS"

export DISPLAY=:99
export XDG_RUNTIME_DIR=/tmp/raport-runtime
mkdir -p "$XDG_RUNTIME_DIR"; chmod 700 "$XDG_RUNTIME_DIR"
export LANG=C.UTF-8
export NO_AT_BRIDGE=1
export GDK_BACKEND=x11
export XLIB_SKIP_ARGB_VISUALS=0

echo "== starting Xvfb :99 (1920x1080x24) =="
pkill -f "Xvfb :99" 2>/dev/null || true
sleep 1
Xvfb :99 -screen 0 1920x1080x24 -nolisten tcp -ac +extension GLX +render -noreset \
  >"$SHOTS/_xvfb.log" 2>&1 &
XVFB_PID=$!
for i in $(seq 1 30); do
  if command -v xdpyinfo >/dev/null 2>&1; then
    xdpyinfo -display :99 >/dev/null 2>&1 && break
  else
    [[ -e /tmp/.X11-unix/X99 ]] && break
  fi
  sleep 0.5
done
echo "Xvfb pid=$XVFB_PID"

echo "== launching dbus session + XFCE =="
dbus-run-session -- bash "$ROOT/scripts/capture-inner.sh" 2>&1 | tee "$SHOTS/_session.log"
rc=${PIPESTATUS[0]}

kill "$XVFB_PID" 2>/dev/null || true
shots=$(find "$SHOTS" -maxdepth 1 -name '*.png' | wc -l)
echo "== captured $shots screenshots (inner rc=$rc) =="
find "$SHOTS" -maxdepth 1 -name '*.png' -printf '%f %s bytes\n' | sort
[[ "$shots" -ge 5 ]] || { echo "ERROR: too few screenshots"; exit 1; }
exit 0

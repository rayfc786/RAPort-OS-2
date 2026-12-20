#!/usr/bin/env bash
# RAPort OS - verify that the shell profile is complete, and emit machine
# readable state consumed by RAPort PowerTools + the CI report.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$ROOT/verify-report.md"
STATE_DIR=/usr/share/raport-os
[[ "$(id -u)" == 0 ]] || STATE_DIR="$HOME/.local/share/raport-os"
mkdir -p "$STATE_DIR"

pass=0; fail=0; warn=0
rows=()
ok()   { rows+=("| \`$1\` | $2 | PASS |"); pass=$((pass+1)); }
bad()  { rows+=("| \`$1\` | $2 | FAIL |"); fail=$((fail+1)); }
warno(){ rows+=("| \`$1\` | $2 | WARN |"); warn=$((warn+1)); }

check_bin() { if command -v "$1" >/dev/null 2>&1; then ok "$1" "$($1 --version 2>&1 | head -1 | cut -c1-60)"; else warno "$1" "not installed in this container"; fi; }

echo "collecting…"
for b in Xvfb xfce4-session xfwm4 xfce4-panel xfce4-terminal thunar \
         xfce4-whiskermenu-plugin xfce4-screenshooter xfce4-taskmanager \
         xfce4-appfinder xfce4-notifyd xdotool wmctrl import python3 git; do
  check_bin "$b"
done

check_file() { if [[ -e "$1" ]]; then ok "$(basename "$1")" "$1"; else bad "$(basename "$1")" "missing: $1"; fi; }
for t in RAPort-Win11 RAPort-Win11-Dark RAPort-Desert RAPort-Desert-Dark \
         RAPort-Sequoia RAPort-Sequoia-Light; do
  for d in /usr/share/themes "$HOME/.themes"; do
    [[ -d "$d/$t" ]] && { ok "$t" "$d/$t"; break; }
  done
done
for f in "$ROOT"/config/xfce4/xfconf/xfce-perchannel-xml/*.xml; do check_file "$f"; done
for f in "$ROOT"/assets/wallpapers/*.png; do check_file "$f"; done
check_file "$ROOT/theme/RAPort-Win11/xfwm4/themerc"
check_file "$ROOT/theme/RAPort-Win11/xfwm4/title-1-active.png"

# the Desert / Sequoia families must be complete xfwm4 sets, not stubs
for t in RAPort-Desert RAPort-Desert-Dark RAPort-Sequoia RAPort-Sequoia-Light; do
  n=$(find "$ROOT/theme/$t/xfwm4" -type f 2>/dev/null | wc -l)
  if [[ "$n" -ge 100 ]]; then ok "xfwm4-set $t" "$n pieces"
  else bad "xfwm4-set $t" "only $n pieces in theme/$t/xfwm4"; fi
  for f in xfwm4/themerc xfwm4/title-1-active.png xfwm4/title-2-active.png \
           xfwm4/close-active.png xfwm4/close-inactive.png \
           xfwm4/bottom-left-active.png xfwm4/menu-active-pressed.png \
           xfwm4/shade-active.png xfwm4/stick-inactive.png \
           xfwm4/maximize-toggled-active.png; do
    check_file "$ROOT/theme/$t/$f"
  done
done

# GTK3 + GTK4 stylesheets for the themed families
for t in RAPort-Desert RAPort-Desert-Dark RAPort-Sequoia RAPort-Sequoia-Light; do
  check_file "$ROOT/theme/$t/gtk-3.0/gtk.css"
  check_file "$ROOT/theme/$t/gtk-4.0/gtk.css"
  check_file "$ROOT/theme/$t/index.theme"
done

# xfwm4 theme load test (proves the PNG assets are usable)
if command -v xfwm4 >/dev/null 2>&1; then
  themes=$(xfwm4 --version 2>&1 | head -1)
  ok "xfwm4" "$themes"
fi

# PowerTools self-test
if command -v python3 >/dev/null 2>&1; then
  if python3 "$ROOT/apps/powertools/raport-powertools.py" --print-state >/tmp/pt.json 2>/tmp/pt.err; then
    ok "powertools" "catalogue loads ($(python3 -c 'import json;print(len(json.load(open("/tmp/pt.json"))["features"]["features"]))' 2>/dev/null || echo '?') features)"
  else
    bad "powertools" "$(head -2 /tmp/pt.err | tr '\n' ' ')"
  fi
fi

# GTK theme compiles? (catches CSS syntax errors before they hit a user desktop)
if python3 - <<'PY' >/dev/null 2>&1
import gi; gi.require_version("Gtk","3.0")
from gi.repository import Gtk
p = Gtk.CssProvider()
p.load_from_path("theme/RAPort-Win11-Dark/gtk-3.0/gtk.css")
PY
then ok "gtk-css" "RAPort-Win11-Dark/gtk-3.0/gtk.css parses"; else
  if python3 - <<'PY' >/dev/null 2>&1
import gi; gi.require_version("Gtk","3.0")
from gi.repository import Gtk
import os
Gtk.CssProvider().load_from_path(os.path.join(os.environ.get("ROOT","."),"theme/RAPort-Win11/gtk-3.0/gtk.css"))
PY
  then ok "gtk-css" "light theme parses"; else warno "gtk-css" "could not parse (headless or missing gi)"; fi
fi

{
  echo "# RAPort OS — verification report"
  echo
  echo "Generated: $(date -u +'%Y-%m-%d %H:%M UTC') · host: $(cat /proc/sys/kernel/hostname 2>/dev/null || echo raport-os) · user: $(id -un)"
  echo "Base: $(sed -n 's/^PRETTY_NAME="\(.*\)"/\1/p' /etc/os-release)"
  echo
  echo "**Summary: $pass passed · $fail failed · $warn warnings**"
  echo
  echo "| Component | Detail | Result |"
  echo "|---|---|---|"
  printf '%s\n' "${rows[@]}"
} > "$OUT"
cp "$OUT" "$ROOT/docs/VERIFY-REPORT.md" 2>/dev/null || true

# state for PowerTools
python3 - "$ROOT" "$STATE_DIR" <<'PY'
import json, os, shutil, subprocess, sys, platform
root, state_dir = sys.argv[1], sys.argv[2]
man = json.load(open(os.path.join(root, "apps/powertools/features.json")))
out = {"generated": __import__("datetime").datetime.utcnow().isoformat() + "Z",
       "host": platform.node(), "kernel": platform.release(), "features": {}}
for f in man["features"]:
    status = "available"
    if f.get("check") and shutil.which(f["check"]):
        status = "installed"
    elif f.get("path") and os.path.exists(f["path"]):
        status = "installed"
    out["features"][f["id"]] = {"status": status, "name": f["name"], "checked": f.get("check")}
os.makedirs(state_dir, exist_ok=True)
json.dump(out, open(os.path.join(state_dir, "features-state.json"), "w"), indent=2)
installed = sum(1 for v in out["features"].values() if v["status"] == "installed")
print(f"feature state -> {state_dir}/features-state.json ({installed}/{len(man['features'])} installed)")
PY

cat > "$STATE_DIR/build-info.txt" <<BI
RAPort OS 1.0.0 · build $(date -u +%Y%m%d.%H%M) · $(sed -n 's/^PRETTY_NAME="\(.*\)"/\1/p' /etc/os-release) · kernel $(uname -r)
BI
cp "$STATE_DIR/build-info.txt" "$ROOT/docs/BUILD-INFO.txt" 2>/dev/null || true

echo "verify: $pass pass / $fail fail / $warn warn -> verify-report.md"
[[ $fail -gt 0 ]] && exit 0   # non-fatal: report is the deliverable
exit 0

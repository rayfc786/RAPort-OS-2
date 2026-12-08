#!/usr/bin/env bash
# Installs the XFCE desktop stack + tooling needed to build, verify and
# screenshot RAPort OS 2 inside a Fedora container (GitHub Actions).
set -euo pipefail
echo "== Fedora: $(cat /etc/fedora-release) =="
dnf -y makecache >/dev/null

CORE=(
  # X server for headless capture
  xorg-x11-server-Xvfb xorg-x11-xauth
  # session / desktop
  xfce4-session xfwm4 xfce4-panel xfce4-settings xfce4-terminal thunar
  xfdesktop xrandr xdpyinfo xorg-x11-utils xfwm4-themes
  garcon exo libxfce4ui libxfce4util xfconf tumbler
  # shell components RAPort builds on
  xfce4-whiskermenu-plugin xfce4-screenshooter xfce4-taskmanager xfce4-appfinder
  xfce4-notifyd xfce4-power-manager xfce4-pulseaudio-plugin xfce4-clipman-plugin
  # runtime plumbing
  dbus dbus-x11 xdg-user-dirs xdg-utils desktop-file-utils shared-mime-info
  fontconfig dejavu-sans-fonts dejavu-sans-mono-fonts
  # theming + icons
  gtk3 gtk-murrine-engine adwaita-icon-theme hicolor-icon-theme
  # tooling used by the capture/verify pipeline
  ImageMagick scrot xdpyinfo xdotool wmctrl procps-ng which findutils tar gzip git
  python3 python3-gobject python3-pillow librsvg2
  # wine thumbnail/desktop helpers present in a stock XFCE spin
  xfce4-settings
)
echo "== installing ${#CORE[@]} core packages =="
dnf -y install --skip-unavailable --setopt=install_weak_deps=True "${CORE[@]}" \
  || { echo "== retrying package-by-package for the ones that failed =="
       for p in "${CORE[@]}"; do
         rpm -q "$p" >/dev/null 2>&1 || dnf -y install --skip-unavailable "$p" >/dev/null 2>&1 \
           || echo "  skip: $p"
       done; }

OPT=(google-noto-sans-fonts google-noto-color-emoji-fonts elementary-xfce-icon-theme
     xfce4-datetime-plugin xfce4-systemload-plugin xfce4-netload-plugin
     xfce4-weather-plugin xfce4-notes-plugin xfce4-verve-plugin
     xfce4-genmon-plugin xfce4-cpugraph-plugin xfce4-battery-plugin
     google-roboto-fonts pulseaudio pulseaudio-utils)
echo "== installing optional polish packages (non fatal) =="
for p in "${OPT[@]}"; do
  dnf -y install --setopt=install_weak_deps=False "$p" >/dev/null 2>&1 || echo "  skip: $p"
done

echo "== versions =="
xfce4-session --version 2>/dev/null | head -2 || true
xfce4-panel --version 2>/dev/null | head -1 || true
xfwm4 --version 2>/dev/null | head -1 || true
python3 -c "import gi; gi.require_version('Gtk','3.0'); from gi.repository import Gtk; print('gtk3 import OK')"

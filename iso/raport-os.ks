# RAPort OS 2 - Fedora XFCE respin kickstart (Professional Workstation edition)
# Build:  livemedia-creator --ks iso/raport-os.ks --iso-only --releasever 45
# See docs/ISO-BUILD.md
text
lang en_US.UTF-8
keyboard us
timezone Asia/Jakarta --utc
selinux --enforcing
firewall --enabled --service=ssh
network --bootproto=dhcp --device=link --activate
rootpw --lock
user --name=raport --groups=wheel,video,audio --plaintext --password=raport

bootloader --timeout=3 --append="rhgb quiet"

zerombr
clearpart --all --initlabel
part /boot/efi --fstype=efi --size=512 --asprimary
part /       --fstype=xfs  --size=14336 --grow
part swap    --size=2048

%packages --ignoremissing
@xfce-desktop
@xfce-apps
# RAPort shell dependencies
xfce4-whiskermenu-plugin
xfce4-screenshooter
xfce4-taskmanager
xfce4-notifyd
xfce4-pulseaudio-plugin
python3-gobject
gtk3
# Professional workstation baseline
firefox
thunar-archive-plugin
p7zip p7zip-plugins unrar
libreoffice-writer libreoffice-calc libreoffice-impress
flatpak
realmd sssd adcli krb5-workstation oddjob-mkhomedir
firewalld firewall-config
timeshift restic
cockpit cockpit-machines
rclone fuse3
wine winetricks cabextract
# branding
fedora-logos generic-logos
%end

%post --erroronfail --log=/root/raport-post.log
set -x
RA=/usr/share/raport-os

# ---- install the RAPort shell from the bundled payload -----------------
if [ -f /run/install/repo/raport-payload.tar.gz ]; then
  mkdir -p /opt/raport-src
  tar -xzf /run/install/repo/raport-payload.tar.gz -C /opt/raport-src
  bash /opt/raport-src/scripts/apply-profile.sh --system
fi

# ---- login screen: Windows-11 style greeter ---------------------------
cat > /etc/lightdm/lightdm-gtk-greeter.conf <<'LDM'
[greeter]
theme-name = RAPort-Win11-Dark
icon-theme-name = Adwaita
font-name = Noto Sans 10
xft-antialias = true
background = /usr/share/backgrounds/raport/raport-bloom-dark.png
default-user-image = /usr/share/pixmaps/raport-os.png
panel-position = none
clock-format = %H:%M
LDM

# ---- default session user profile -------------------------------------
install -d -m 0755 /etc/skel/.config/gtk-3.0
cat > /etc/skel/.config/gtk-3.0/settings.ini <<'GTK'
[Settings]
gtk-theme-name=RAPort-Win11-Dark
gtk-icon-theme-name=Adwaita
gtk-font-name=Noto Sans 10
gtk-application-prefer-dark-theme=1
GTK

# ---- enterprise defaults ----------------------------------------------
systemctl enable firewalld sshd cockpit.socket 2>/dev/null || true
usermod -aG wheel raport 2>/dev/null || true

# ---- release identity --------------------------------------------------
cat > /etc/raport-os-release <<'REL'
RAPort OS 2.0.0 (Professional Workstation)
Base: Fedora Linux with XFCE
Shell: RAPort Win11 shell - PowerTools, taskbar, Win11 decorations
Support: https://github.com/rayfc786/RAPort-OS-2
REL
sed -i 's/^PRETTY_NAME=.*/PRETTY_NAME="RAPort OS 2 (Professional Workstation)"/' /etc/os-release
%end

%post --nochroot
cp /etc/os-release /mnt/sysimage/etc/os-release 2>/dev/null || true
%end

#!/usr/bin/env bash
# RAPort OS 2 - feature installer for an existing Fedora XFCE installation.
#
#   sudo ./installer/install.sh --profile core        # shell only (fast)
#   sudo ./installer/install.sh --profile pro         # + wine, apps, gaming, codecs
#   sudo ./installer/install.sh --profile enterprise  # + AD, firewall, backups, remote
#   sudo ./installer/install.sh --list                # show the catalogue
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROFILE=core
DRY=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile) PROFILE="${2:-core}"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    --list) PROFILE=list; shift ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) echo "unknown option: $1"; exit 2 ;;
  esac
done

mapfile -t PKGS < <(python3 - "$ROOT" "$PROFILE" <<'PY'
import json, sys
root, profile = sys.argv[1], sys.argv[2]
d = json.load(open(f"{root}/apps/powertools/features.json"))["features"]
if profile == "list":
    for f in d:
        print(f"# {f['tier']:10s} {f['id']:16s} {f['name']}", file=sys.stderr)
    sys.exit(0)
tiers = {"core": {"core"}, "pro": {"core", "pro"}, "enterprise": {"core", "pro", "enterprise"}}[profile]
seen = set()
for f in d:
    if f.get("tier") in tiers:
        for p in f.get("packages", []):
            if p not in seen:
                seen.add(p); print(p)
PY
)

if [[ "$PROFILE" == "list" ]]; then exit 0; fi
echo "== RAPort OS 2 profile: $PROFILE · ${#PKGS[@]} packages =="
[[ $DRY == 1 ]] && { printf '  %s\n' "${PKGS[@]}"; exit 0; }

if [[ "$(id -u)" != 0 ]]; then
  echo "root required: sudo ./installer/install.sh --profile $PROFILE" >&2; exit 1
fi

# repo extras that Fedora does not ship (best effort, never fatal)
dnf -y install \
  https://download1.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm \
  https://download1.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-$(rpm -E %fedora).noarch.rpm \
  >/dev/null 2>&1 || echo "  note: RPM Fusion not enabled (some gaming/codec packages will be skipped)"

for p in "${PKGS[@]}"; do
  if rpm -q "$p" >/dev/null 2>&1; then continue; fi
  echo "  -> $p"
  dnf -y install --skip-unavailable "$p" >/dev/null 2>&1 || echo "     skipped (not available): $p"
done

flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo 2>/dev/null || true

echo "== applying the RAPort shell profile =="
bash "$ROOT/scripts/apply-profile.sh" --system
bash "$ROOT/scripts/verify-profile.sh" || true
echo
echo "Done. Log out and back in (or run 'xfce4-panel --restart') to see the RAPort shell."

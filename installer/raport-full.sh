#!/usr/bin/env bash
# raport-full — ONE CLICK: activate every RAPort OS 2 feature pack.
#
#   sudo raport-full                       # everything (default profile: full)
#   sudo raport-full --profile core        # shell + everyday apps only
#   sudo raport-full --profile pro         # + Windows apps, media, gaming, phone link
#   sudo raport-full --profile creative    # + the whole creative/production suite
#   sudo raport-full --profile enterprise  # + AD, firewall, backups, remote access
#   sudo raport-full --list                # show what each profile installs, change nothing
#   sudo raport-full --dry-run             # print the resolved plan, install nothing
#   sudo raport-full --yes --notify        # unattended (used by the desktop launcher)
#
# Everything is driven by apps/powertools/features.json — the same catalogue the
# PowerTools GUI reads — so the CLI, the GUI and the documentation can never drift.
#
# Licensing: this script installs *free software from official repositories* plus the
# RAPort shell that lives in this repository. It does not download, unpack or
# redistribute the paid Winux Pro / Zorin OS Pro images; the "Pro" functionality is
# reproduced by configuration (layouts, PowerTools) and by installing the same
# open-source applications those editions merely pre-bundle.
set -uo pipefail

VERSION="2.0.0"
SELF="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"

PROFILE="full"
DRY=0
ASSUME_YES=0
WANT_FLATPAK=1
WANT_RPMFUSION=1
WANT_NVIDIA=0
NOTIFY=0
QUIET=0

# ---------------------------------------------------------------- locate the repo
find_root() {
  local cand
  for cand in "${RAPORT_ROOT:-}" "$(cd "$(dirname "$SELF")/.." && pwd)" \
              /usr/share/raport-os /opt/raport-os; do
    [[ -n "$cand" && -f "$cand/apps/powertools/features.json" ]] && { echo "$cand"; return 0; }
  done
  return 1
}
ROOT="$(find_root || true)"

LOG="${RAPORT_FULL_LOG:-/var/log/raport-full.log}"
[[ -w "$(dirname "$LOG")" ]] || LOG="${TMPDIR:-/tmp}/raport-full.log"

B=$'\e[1m'; D=$'\e[0m'; A=$'\e[38;5;69m'; G=$'\e[38;5;245m'; Y=$'\e[38;5;214m'; R=$'\e[38;5;203m'
say()  { [[ $QUIET == 1 ]] || printf '%s\n' "$*"; printf '%s %s\n' "$(date +%H:%M:%S)" "$*" >>"$LOG" 2>/dev/null; }
step() { [[ $QUIET == 1 ]] || printf '\n%s==%s %s%s\n' "$A" "$D" "$B$*" "$D"; printf '== %s\n' "$*" >>"$LOG" 2>/dev/null; }
warn() { printf '%s!%s %s\n' "$Y" "$D" "$*"; printf '! %s\n' "$*" >>"$LOG" 2>/dev/null; }
die()  { printf '%s✗%s %s\n' "$R" "$D" "$*" >&2; printf 'x %s\n' "$*" >>"$LOG" 2>/dev/null; exit 1; }

usage() { sed -n '2,20p' "$SELF" | sed 's/^# \{0,1\}//'; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile)     PROFILE="${2:-full}"; shift 2 ;;
    --profile=*)   PROFILE="${1#*=}"; shift ;;
    --dry-run|-n)  DRY=1; shift ;;
    --yes|-y)      ASSUME_YES=1; shift ;;
    --no-flatpak)  WANT_FLATPAK=0; shift ;;
    --no-rpmfusion) WANT_RPMFUSION=0; shift ;;
    --nvidia)      WANT_NVIDIA=1; shift ;;
    --notify)      NOTIFY=1; shift ;;
    --quiet)       QUIET=1; shift ;;
    --list)        PROFILE="list"; shift ;;
    -h|--help)     usage; exit 0 ;;
    *)             printf 'unknown option: %s (try --help)\n' "$1" >&2; exit 2 ;;
  esac
done

[[ -n "$ROOT" ]] || die "features.json not found — run this from the RAPort-OS-2 checkout or after installing the shell"

# ------------------------------------------------------------------ the resolver
# Emits, from features.json alone:
#   PKG dnf     <name>
#   PKG flatpak <appid>
#   FEAT <id>   <name>   <tier>
# Tiers: core ⊂ pro ⊂ full(all) and enterprise; "creative" = pro + production apps.
resolve() {
  python3 - "$ROOT" "$PROFILE" <<'PY'
import json, re, sys

root, profile = sys.argv[1], sys.argv[2]
feats = json.load(open(f"{root}/apps/powertools/features.json"))["features"]

if profile in ("list", "help"):
    order = {"core": 0, "pro": 1, "optional": 2, "enterprise": 3}
    for f in sorted(feats, key=lambda x: (order.get(x.get("tier", "optional"), 9), x["name"])):
        pkgs = ", ".join(f.get("packages", [])) or "-"
        print(f"  {f.get('tier','optional'):10s} {f['id']:16s} {f['name']}\n{'':29s}{pkgs}")
    sys.exit(0)

select = {
    "core":       {"core"},
    "pro":        {"core", "pro"},
    "creative":   {"core", "pro", "optional"},
    "enterprise": {"core", "pro", "enterprise"},
    "full":       {"core", "pro", "optional", "enterprise"},
}[profile]

# A Flatpak application id looks like org.vendor.App: at least three dot-separated
# segments, no dashes, ends in a capitalised CamelCase token.
def is_flatpak(p: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9_]+(\.[A-Za-z0-9_]+){2,}", p)) and "-" not in p

seen = set()
for f in feats:
    if f.get("tier") not in select:
        continue
    print(f"FEAT\t{f['id']}\t{f['name']}\t{f.get('tier')}")
    for p in f.get("packages", []) or []:
        kind = "flatpak" if is_flatpak(p) else "dnf"
        key = (kind, p)
        if key in seen:
            continue
        seen.add(key)
        print(f"PKG\t{kind}\t{p}")
PY
}

PLAN="$(resolve)" || die "could not resolve the feature plan"

if [[ "$PROFILE" == "list" ]]; then
  printf '%sRAPort OS 2 · feature catalogue (%s)%s\n\n' "$B" "$VERSION" "$D"
  printf '%s\n' "$PLAN"
  printf '\nprofiles: core · pro · creative · enterprise · full (default)\n'
  exit 0
fi

FEAT_IDS=(); DNF=(); FLAT=()
while IFS=$'\t' read -r kind a b c; do
  case "$kind" in
    FEAT) FEAT_IDS+=("$a") ;;
    PKG)  [[ "$a" == "dnf" ]] && DNF+=("$b") || FLAT+=("$b") ;;
  esac
done <<< "$PLAN"

[[ ${#DNF[@]} -gt 0 || ${#FLAT[@]} -gt 0 ]] || die "profile '$PROFILE' resolved to nothing"

HAVE_DNF=0; command -v dnf >/dev/null 2>&1 && HAVE_DNF=1
HAVE_FLATPAK=0; command -v flatpak >/dev/null 2>&1 && HAVE_FLATPAK=1

step "RAPort OS 2 · one-click activation"
say "profile    : ${B}${PROFILE}${D}   (${#FEAT_IDS[@]} features · ${#DNF[@]} dnf packages · ${#FLAT[@]} flatpaks)"
say "repo root  : $ROOT"
say "log        : $LOG"
[[ $HAVE_DNF == 0 ]] && warn "dnf not found (not a Fedora/RPM system) — dnf steps will be skipped"

if [[ $DRY == 1 ]]; then
  step "dry run — nothing will be installed"
  printf '  %-10s %s\n' "dnf" "${DNF[*]:-(none)}"
  printf '  %-10s %s\n' "flatpak" "${FLAT[*]:-(none)}"
  printf '  %-10s %s\n' "features" "${FEAT_IDS[*]}"
  exit 0
fi

[[ "$(id -u)" == 0 ]] || die "root required: sudo raport-full --profile $PROFILE"
if [[ $ASSUME_YES == 0 ]]; then
  printf '\nProceed? [Y/n] '; read -r reply || reply=y
  [[ "${reply:-y}" =~ ^([yY]|yes|)$ ]] || { say "aborted"; exit 0; }
fi

FAILED=(); OK=()

count_ok() { OK+=("$1"); }

# ------------------------------------------------------------- RPM Fusion (gaming)
if [[ $HAVE_DNF == 1 && $WANT_RPMFUSION == 1 ]]; then
  step "RPM Fusion (Steam · MangoHud · codecs · NVIDIA)"
  rel="$(rpm -E %fedora 2>/dev/null || echo 0)"
  if [[ "$rel" != "0" ]] && ! rpm -q rpmfusion-free-release >/dev/null 2>&1; then
    dnf -y install \
      "https://download1.rpmfusion.org/free/fedora/rpmfusion-free-release-${rel}.noarch.rpm" \
      "https://download1.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-${rel}.noarch.rpm" \
      >>"$LOG" 2>&1 && say "  RPM Fusion enabled" || warn "RPM Fusion could not be enabled (gaming/codecs may be skipped)"
  else
    say "  RPM Fusion already present (or Fedora release unknown)"
  fi
fi

# ------------------------------------------------------------------- dnf packages
if [[ $HAVE_DNF == 1 && ${#DNF[@]} -gt 0 ]]; then
  step "Installing ${#DNF[@]} dnf packages in one transaction"
  TO_INSTALL=()
  for p in "${DNF[@]}"; do
    rpm -q "$p" >/dev/null 2>&1 || TO_INSTALL+=("$p")
  done
  if [[ ${#TO_INSTALL[@]} -eq 0 ]]; then
    say "  everything already installed"
    for p in "${DNF[@]}"; do count_ok "$p"; done
  else
    say "  to install: ${#TO_INSTALL[@]} (${#DNF[@]} requested)"
    if dnf -y --setopt=install_weak_deps=False install --skip-unavailable "${TO_INSTALL[@]}" >>"$LOG" 2>&1; then
      say "  batch install finished"
      for p in "${DNF[@]}"; do
        if rpm -q "$p" >/dev/null 2>&1; then count_ok "$p"; else FAILED+=("dnf:$p"); fi
      done
    else
      warn "batch install reported an error — retrying one by one"
      for p in "${TO_INSTALL[@]}"; do
        if dnf -y --setopt=install_weak_deps=False install --skip-unavailable "$p" >>"$LOG" 2>&1; then
          count_ok "$p"
        else
          FAILED+=("dnf:$p")
        fi
      done
    fi
  fi
fi

# ---------------------------------------------------------------- Flatpak apps
if [[ ${#FLAT[@]} -gt 0 ]]; then
  if [[ $WANT_FLATPAK == 0 ]]; then
    warn "flatpak disabled (--no-flatpak): ${#FLAT[@]} apps skipped"
    for p in "${FLAT[@]}"; do FAILED+=("flatpak-disabled:$p"); done
  else
    step "Flatpak applications (${#FLAT[@]})"
    if [[ $HAVE_FLATPAK == 0 ]]; then
      if [[ $HAVE_DNF == 1 ]] && dnf -y install flatpak >>"$LOG" 2>&1; then HAVE_FLATPAK=1; fi
    fi
    if [[ $HAVE_FLATPAK == 0 ]]; then
      warn "flatpak unavailable — skipped: ${FLAT[*]}"
      for p in "${FLAT[@]}"; do FAILED+=("flatpak-missing:$p"); done
    else
      flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo >>"$LOG" 2>&1 \
        || warn "could not add the Flathub remote"
      for p in "${FLAT[@]}"; do
        if flatpak info "$p" >/dev/null 2>&1; then count_ok "flatpak:$p"; continue; fi
        say "  -> $p"
        if flatpak install -y --noninteractive flathub "$p" >>"$LOG" 2>&1; then
          count_ok "flatpak:$p"
        else
          FAILED+=("flatpak:$p")
        fi
      done
    fi
  fi
fi

# ------------------------------------------------------------------ NVIDIA (opt-in)
if [[ $WANT_NVIDIA == 1 && $HAVE_DNF == 1 ]]; then
  step "NVIDIA proprietary driver (opt-in)"
  if dnf -y install akmod-nvidia xorg-x11-drv-nvidia-cuda >>"$LOG" 2>&1; then
    say "  akmod-nvidia installed (builds on next boot)"
  else
    warn "NVIDIA driver not installed (RPM Fusion missing or unsupported hardware)"
  fi
fi

# ------------------------------------------------------------ shell + layout + state
step "Applying the RAPort OS 2 shell profile"
if [[ -x "$ROOT/scripts/apply-profile.sh" || -f "$ROOT/scripts/apply-profile.sh" ]]; then
  if bash "$ROOT/scripts/apply-profile.sh" --system >>"$LOG" 2>&1; then
    say "  shell profile applied (themes · panel · xfconf · launchers)"
  else
    warn "apply-profile.sh reported an error — see $LOG"
  fi
else
  warn "apply-profile.sh not found next to the catalogue; shell left untouched"
fi

if command -v raport-layout >/dev/null 2>&1; then
  raport-layout win11 >>"$LOG" 2>&1 && say "  layout preset: win11" || warn "layout preset not applied"
fi

step "Recording activation state for PowerTools"
python3 - "$ROOT" "${FEAT_IDS[@]}" <<'PY' 2>/dev/null || warn "could not write features-state.json"
import json, os, sys, datetime
root, ids = sys.argv[1], sys.argv[2:]
paths = [f"{root}/apps/powertools/features-state.json",
         "/usr/share/raport-os/features-state.json"]
stamp = datetime.datetime.now().replace(microsecond=0).isoformat()
for p in paths:
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        data = {}
        if os.path.exists(p):
            data = json.load(open(p))
        feats = data.setdefault("features", {})
        for i in ids:
            feats[i] = {"status": "Installed", "since": stamp, "by": "raport-full"}
        data["profile"] = os.environ.get("RAPORT_PROFILE", "full")
        json.dump(data, open(p, "w"), indent=2)
    except Exception:
        continue
print(f"state written: {len(ids)} features -> {paths[0]}")
PY

# ------------------------------------------------------------------------ summary
INSTALLED=$(rpm -qa 2>/dev/null | wc -l)
step "Summary"
printf '  %-18s %s\n' "profile"      "$PROFILE"
printf '  %-18s %s\n' "features marked" "${#FEAT_IDS[@]}"
printf '  %-18s %s\n' "packages ok"  "${#OK[@]}"
printf '  %-18s %s\n' "skipped/failed" "${#FAILED[@]}"
if [[ ${#FAILED[@]} -gt 0 ]]; then
  printf '\n  %sNot activated%s (usually unavailable in the enabled repositories):\n' "$Y" "$D"
  printf '    %s\n' "${FAILED[@]}"
  printf '  Re-run later, or enable RPM Fusion/Flathub and try again. Full log: %s\n' "$LOG"
fi
printf '\n  Next: log out and back in (or run %sxfce4-panel -r%s), then open %sPowerTools → Layouts%s\n' "$A" "$D" "$A" "$D"

if [[ $NOTIFY == 1 ]] && command -v notify-send >/dev/null 2>&1; then
  notify-send -a "RAPort OS 2" -i preferences-system \
    "Feature activation finished" \
    "$PROFILE · ${#OK[@]} packages ready · ${#FAILED[@]} skipped — log: $LOG" 2>/dev/null || true
fi

step "Done · ${#OK[@]} packages ready"
exit 0

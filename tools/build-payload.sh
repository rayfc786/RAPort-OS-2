#!/usr/bin/env bash
# Assemble the payload an ISO build consumes.
#
#   tools/build-payload.sh nano /tmp/raport-payload
#
# Layout of the produced directory:
#   repo.tar.gz     the RAPort OS tree (theme, config, apps, scripts, assets, installer)
#   ks/             rendered kickstart + cmdline for the edition
#   ram/            zram / sysctl / dracut config for RAM-boot editions
#   cmdline.txt     the kernel command line the edition boots with
#
# The kickstart is rendered with --payload pointing at this directory, so
# `%post --nochroot` can find repo.tar.gz on the build host.
set -euo pipefail

ED="${1:?usage: build-payload.sh <edition> [outdir]}"
OUT="${2:-/tmp/raport-payload}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

rm -rf "$OUT"
mkdir -p "$OUT/ks" "$OUT/ram"

python3 "$ROOT/tools/build-iso.py" --render "$ED" --outdir "$OUT/ks" --payload "$OUT"

tar -czf "$OUT/repo.tar.gz" -C "$ROOT" \
    --exclude='.git' \
    --exclude='screenshots' \
    --exclude='iso/generated' \
    --exclude='__pycache__' \
    theme config apps scripts assets installer iso tools LICENSE README.md

cp -f "$OUT/ks/cmdline-$ED.txt" "$OUT/cmdline.txt"
cp -f "$OUT/ks/ram/"* "$OUT/ram/" 2>/dev/null || true

printf 'squashfs payload : %s\n' "$(du -h "$OUT/repo.tar.gz" | cut -f1)"
printf 'kickstart        : %s\n' "$(du -h "$OUT/ks/raport-os-$ED.ks" | cut -f1)"
printf 'cmdline          : %s\n' "$(cat "$OUT/cmdline.txt")"

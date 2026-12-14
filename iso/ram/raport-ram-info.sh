#!/usr/bin/env bash
# raport-ram-info — tunjukkan apakah sistem berjalan dari RAM dan berapa hematnya.
set -uo pipefail
echo "== RAPort OS · status RAM =="
awk '/MemTotal|MemAvailable|SwapTotal/{printf "%-14s %8.1f MiB\n", $1, $2/1024}' /proc/meminfo
echo "cmdline     : $(cat /proc/cmdline)"
if grep -q 'rd.live.ram' /proc/cmdline; then
  echo "mode        : RAM boot AKTIF (rootfs disalin ke tmpfs, media bisa dicabut)"
else
  echo "mode        : live dari media (rootfs dibaca dari squashfs)"
fi
if command -v zramctl >/dev/null 2>&1; then
  echo "-- zram --"; zramctl --output-all 2>/dev/null | head -5
fi
echo "-- overlay --"; mount | grep -E 'overlay|tmpfs on /' | head -3

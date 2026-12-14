#!/usr/bin/env bash
# Assemble a bootable hybrid ISO from a livemedia-creator PXE live runtime.
#
#   tools/assemble-iso.sh <edition> <runtime-dir> <out.iso>
#
# Why not `livemedia-creator --make-iso`?  Its boot-image stage shells out to
# `grub2-mkimage -O i386-pc-eltorito`, which needs a module set the Fedora 45
# container does not ship, and the whole install then has to be redone to retry.
# `--make-pxe-live` already produced exactly what an ISO needs (vmlinuz, initrd,
# LiveOS/squashfs.img), so this script does the ISO9660/El Torito assembly itself
# with xorriso, syslinux (BIOS) and a small FAT EFI image (UEFI).
#
# Produces: a hybrid ISO that boots on BIOS (isolinux) and UEFI (shim+grub).
set -euo pipefail

ED="${1:?usage: assemble-iso.sh <edition> <runtime-dir> <out.iso>}"
RUNTIME="${2:?missing runtime dir}"
OUT="${3:?missing output iso path}"

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ISOROOT="$(mktemp -d /var/tmp/isorooot.XXXXXX)"
VOLID="RAPORT_OS_$(echo "$ED" | tr '[:lower:]' '[:upper:]')"
LABEL="$VOLID"

log() { printf '\033[38;5;69m[iso]\033[0m %s\n' "$*"; }

# --- 1. locate what livemedia-creator produced ------------------------------
log "runtime tree: $RUNTIME"
VMLINUZ=$(find "$RUNTIME" -type f \( -name 'vmlinuz*' \) | sort | head -1)
INITRD=$(find "$RUNTIME" -type f \( -name 'initrd*.img' -o -name 'initramfs*.img' \) | sort | head -1)
SQUASH=$(find "$RUNTIME" -type f \( -name 'live-rootfs.squashfs.img' -o -name 'squashfs.img' \
                                             -o -name '*.squashfs.img' \) | sort | head -1)
for f in VMLINUZ INITRD SQUASH; do
  [[ -n "${!f}" && -s "${!f}" ]] || { echo "missing $f in $RUNTIME" >&2; exit 2; }
done
log "kernel $(basename "$VMLINUZ") · initrd $(basename "$INITRD") · squashfs $(du -h "$SQUASH" | cut -f1)"

# --- 2. media layout -------------------------------------------------------
mkdir -p "$ISOROOT"/{isolinux,images/pxeboot,LiveOS,EFI/BOOT}
cp -f "$VMLINUZ" "$ISOROOT/images/pxeboot/vmlinuz"
cp -f "$INITRD"  "$ISOROOT/images/pxeboot/initrd.img"
cp -f "$SQUASH"  "$ISOROOT/LiveOS/squashfs.img"

# kernel command line: live rootfs from the ISO label + the edition's own args
EDARGS="$(cat "$RUNTIME/../cmdline.txt" 2>/dev/null || cat /tmp/raport-payload/cmdline.txt 2>/dev/null || true)"
CMDLINE="root=live:CDLABEL=$LABEL rd.live.image quiet rhgb ${EDARGS}"
echo "$CMDLINE" > "$ISOROOT/raport-cmdline.txt"
log "cmdline: $CMDLINE"

# --- 3. BIOS boot: isolinux -------------------------------------------------
for f in isolinux.bin ldlinux.c32 libcom32.c32 libutil.c32 vesamenu.c32 menu.c32 boot.msg; do
  src="/usr/share/syslinux/$f"
  [[ -f "$src" ]] && cp -f "$src" "$ISOROOT/isolinux/" || log "warn: $src not present"
done
cat > "$ISOROOT/isolinux/isolinux.cfg" <<CFG
default raport
prompt 0
timeout 100
display boot.msg

label raport
  menu label ^RAPort OS $(echo "$ED" | awk '{print toupper(substr($0,1,1)) substr($0,2)}') — live
  kernel /images/pxeboot/vmlinuz
  append initrd=/images/pxeboot/initrd.img $CMDLINE

label raport-basic
  menu label RAPort OS — safe graphics (nomodeset)
  kernel /images/pxeboot/vmlinuz
  append initrd=/images/pxeboot/initrd.img $CMDLINE nomodeset

label local
  menu label Boot from ^hard disk
  localboot 0
CFG

# --- 4. UEFI boot: small FAT image with shim + grub ------------------------
EFI_SHIM=""
for c in /boot/efi/EFI/fedora/shimx64.efi /boot/efi/EFI/BOOT/BOOTX64.EFI /usr/lib/efi/shimx64.efi; do
  [[ -f "$c" ]] && { EFI_SHIM="$c"; break; }
done
EFI_GRUB=""
for c in /boot/efi/EFI/fedora/grubx64.efi /usr/lib/efi/grubx64.efi /boot/efi/EFI/BOOT/grubx64.efi; do
  [[ -f "$c" ]] && { EFI_GRUB="$c"; break; }
done

if [[ -n "$EFI_SHIM" && -n "$EFI_GRUB" ]] && command -v mkfs.vfat >/dev/null; then
  log "UEFI: shim=$(basename "$EFI_SHIM") grub=$(basename "$EFI_GRUB")"
  cat > "$ISOROOT/EFI/BOOT/grub.cfg" <<CFG
set timeout=5
set default=0
menuentry "RAPort OS $(echo "$ED" | awk '{print toupper(substr($0,1,1)) substr($0,2)}') — live" {
  linuxefi /images/pxeboot/vmlinuz $CMDLINE
  initrdefi /images/pxeboot/initrd.img
}
menuentry "RAPort OS — safe graphics (nomodeset)" {
  linuxefi /images/pxeboot/vmlinuz $CMDLINE nomodeset
  initrdefi /images/pxeboot/initrd.img
}
CFG
  dd if=/dev/zero of="$ISOROOT/images/efiboot.img" bs=1M count=24 status=none
  mkfs.vfat -n RAPORTEFI "$ISOROOT/images/efiboot.img" >/dev/null
  mcopy -i "$ISOROOT/images/efiboot.img" "$EFI_SHIM" ::/EFI/BOOT/BOOTX64.EFI 2>/dev/null || \
    { mmd -i "$ISOROOT/images/efiboot.img" ::/EFI ::/EFI/BOOT; \
      mcopy -i "$ISOROOT/images/efiboot.img" "$EFI_SHIM" ::/EFI/BOOT/BOOTX64.EFI; }
  mmd -i "$ISOROOT/images/efiboot.img" ::/EFI/BOOT 2>/dev/null || true
  mcopy -i "$ISOROOT/images/efiboot.img" "$EFI_GRUB" ::/EFI/BOOT/grubx64.efi
  mcopy -i "$ISOROOT/images/efiboot.img" "$ISOROOT/EFI/BOOT/grub.cfg" ::/EFI/BOOT/grub.cfg
  HAVE_EFI=1
else
  log "warn: shim/grub2-efi not found — building a BIOS-only ISO"
  rm -f "$ISOROOT/images/efiboot.img"
  HAVE_EFI=0
fi

# --- 5. build the ISO ------------------------------------------------------
mkdir -p "$(dirname "$OUT")"
rm -f "$OUT"
XORRISO_ARGS=(
  -as mkisofs
  -iso-level 3 -full-iso9660-filenames -joliet -joliet-long
  -volid "$LABEL"
  -publisher "RAPort OS" -preparer "RAPort OS build pipeline"
  -isohybrid-mbr /usr/share/syslinux/isohdpfx.bin
  -c isolinux/boot.cat
  -b isolinux/isolinux.bin -no-emul-boot -boot-load-size 4 -boot-info-table
)
if [[ "${HAVE_EFI:-0}" == 1 ]]; then
  XORRISO_ARGS+=(-eltorito-alt-boot -e images/efiboot.img -no-emul-boot -isohybrid-gpt-basdat)
fi
xorriso "${XORRISO_ARGS[@]}" -o "$OUT" "$ISOROOT"

# --- 6. checks + integrity -------------------------------------------------
implantisomd5 "$OUT" >/dev/null 2>&1 || log "warn: implantisomd5 skipped"
SHA=$(sha256sum "$OUT" | tee "$(dirname "$OUT")/SHA256SUMS")
log "built $OUT ($(du -h "$OUT" | cut -f1))"
log "$SHA"
log "contents:"
xorriso -indev "$OUT" -find / -maxdepth 2 -type f 2>/dev/null | sed -n '1,25p' || true
rm -rf "$ISOROOT"

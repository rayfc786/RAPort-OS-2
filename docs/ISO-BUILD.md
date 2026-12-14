# Building the RAPort OS ISO (Fedora respin)

> **Tiga edisi.** Semua kickstart di repo ini **dihasilkan** dari `iso/versions.json`
> oleh `tools/build-iso.py` — jangan diedit tangan. Lihat `docs/VERSIONS.md` untuk
> matriks Nano / Air / Pro dan `docs/RAM-BOOT.md` untuk edisi yang hidup di RAM.
>
> ```bash
> python3 tools/build-iso.py --list        # matriks edisi
> python3 tools/build-iso.py --validate    # fitur vs apps/powertools/features.json
> python3 tools/build-iso.py --render-all --outdir iso/generated
> ```
>
> Lalu bangun per edisi:
>
> ```bash
> for e in nano air pro; do
>   sudo livemedia-creator --ks iso/generated/raport-os-$e.ks --no-virt \
>     --project "RAPort OS $(tr '[:lower:]' '[:upper:]' <<< ${e:0:1})${e:1}" \
>     --releasever 45 --resultdir /var/tmp/raport-$e \
>     --iso-only --iso-name RAPort-OS-$e-x86_64.iso --volid RAPORT_$e
> done
> ```
>
> Nano memakai `rd.live.ram=1`, Air `hybrid`, Pro `disk`; `iso/generated/cmdline-<edisi>.txt`
> berisi parameter kernel yang harus ditempel ke bootloader (dibaca `%post --nochroot`).

The ISO job is intentionally **separate** from the screenshot pipeline: an ISO build
needs loop devices and ~20 GB, so it is run on a Fedora host (or a privileged
runner), while every push validates the kickstart instead.

## 0. The GitHub Actions path (what the repo actually does)

> `--make-iso` is deliberately **not** used: its boot-image stage calls
> `grub2-mkimage -O i386-pc-eltorito`, which needs a module set the Fedora 45
> container does not ship, so it fails after the full install. `--make-pxe-live`
> produces the same runtime (`vmlinuz`, `initrd.img`, `LiveOS/squashfs.img`) and
> `tools/assemble-iso.sh` builds a hybrid BIOS+UEFI ISO from it with xorriso.

The `iso-build` job in `.github/workflows/build.yml` builds a real bootable ISO per
edition, **after** the shell job has proved the desktop renders:

```bash
# local equivalent of what the workflow runs inside fedora:45 (privileged)
dnf -y install lorax pykickstart anaconda-tui anaconda-install-env-deps \
               xorriso squashfs-tools syslinux isomd5sum createrepo_c
bash tools/build-payload.sh nano /tmp/raport-payload      # repo tarball + ks + cmdline
# 1) anaconda installs the edition into a loopback image and squashes it
livemedia-creator --make-pxe-live --no-virt \
  --ks /tmp/raport-payload/ks/raport-os-nano.ks \
  --project "RAPort OS" --releasever 45 \
  --resultdir /var/tmp/pxe-nano --tmp /var/tmp/lmc-nano \
  --logfile /var/tmp/build-nano.log

# 2) the ISO9660/El Torito assembly is done here (BIOS isolinux + UEFI shim/grub)
bash tools/assemble-iso.sh nano /var/tmp/pxe-nano \
     /var/tmp/result-nano/RAPort-OS-nano-x86_64.iso
```

Trigger it with *Run workflow* → **build_iso = true** (`workflow_dispatch`), or push a
commit whose message contains `[iso]`. Artefacts: `raport-os-iso-nano`, `-air`, `-pro`
(each `*.iso` + `SHA256SUMS`, 30 days) and `raport-os-iso-<edition>-logs` (anaconda +
livemedia-creator logs, kickstart as built).

The ISO ships the whole RAPort OS desktop, not just a package list: `%post --nochroot`
unpacks `repo.tar.gz` (theme, panel profile, PowerTools, `raport-layout`, `raport-full`)
into the image, then `apply-profile.sh --system` installs it system-wide, so the live
session boots straight into the Win11-class shell with autologin (`raport`/`raport`).

## 1. On a Fedora workstation

```bash
sudo dnf install -y lorax pykickstart anaconda-tui
git clone https://github.com/rayfc786/RAPort-OS-2 && cd RAPort-OS-2

# bundle the shell payload next to the kickstart
tar --exclude=.git --exclude=screenshots -czf /tmp/raport-payload.tar.gz \
    theme config apps scripts assets

sudo livemedia-creator \
  --ks iso/raport-os.ks \
  --no-virt \
  --project "RAPort OS" --releasever 45 \
  --iso-only --iso-name RAPort-OS-2.0-x86_64.iso \
  --resultdir /var/tmp/raport-iso \
  --make-iso --volid RAPORT_OS_2
```

Copy `/tmp/raport-payload.tar.gz` to the repo root of the installer medium
(`/run/install/repo/`) so the `%post` section can apply the shell profile.

## 2. In CI

`iso-validate` in `.github/workflows/build.yml` runs `ksvalidator` on every push so
the kickstart can never drift out of sync with the scripts.

## 3. Optional: Windows-style boot splash

```bash
sudo dnf install -y plymouth-plugin-script
sudo mkdir -p /usr/share/plymouth/themes/raport
# use assets/branding/raport-os-256.png + raport-bloom-dark.png
sudo plymouth-set-default-theme -R raport
# add to kernel cmdline:  rhgb quiet splash
```

## 4. Flashing & first boot

```bash
sudo dnf install -y mediawriter        # Fedora Media Writer (GUI) or:
sudo dd if=RAPort-OS-2.0-x86_64.iso of=/dev/sdX bs=8M status=progress oflag=sync
```

First boot lands on the LightDM greeter (Win11 wallpaper, no panel) and then the
RAPort shell: taskbar, Start, PowerTools. `Super+I` opens PowerTools, `Super+E`
opens files, `Super+←/→` snaps windows.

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

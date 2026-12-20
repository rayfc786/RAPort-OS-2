# RAPort OS — aktivasi lengkap dengan satu klik

> **Satu perintah, semua fitur.** Skrip ini mengaktifkan seluruh paket fitur RAPort OS
> — shell Windows 11, 12 layout desktop, katalog 33 fitur, dukungan aplikasi Windows,
> suite kreatif & produktivitas, phone link, codec media, tumpukan gaming, backup,
> sampai remote access — dengan dukungan Fedora, RPM Fusion, dan Flathub.

```bash
# di Fedora (butuh root):
sudo raport-full                        # profil "full" = semuanya
# atau langsung dari checkout tanpa instal shell dulu:
sudo ./installer/raport-full.sh --profile full
```

Tanpa argumen lain, skrip akan menampilkan ringkasan rencana lalu meminta konfirmasi `[Y/n]`.

---

## 1. Kenapa ini legal — dan apa yang *tidak* diambil

Permintaan aslinya: "ambil semua fitur Winux dan Zorin OS termasuk versi Pro, dari hasil
ekstrak ISO". Yang bisa dipertanggungjawabkan dan yang tidak:

| Objek | Status | Perlakuan di RAPort OS |
|---|---|---|
| **Perilaku/konfigurasi** (posisi panel, dock, menu, ukuran ikon, sisi tombol, skema warna) | bukan objek hak cipta — konfigurasi fungsional | **direkonstruksi** dari dokumentasi publik → `raport-layout` (12 preset) |
| **Aplikasi yang dibundel versi Pro** (Kdenlive, GIMP, Inkscape, Blender, Ardour, Planify, Xournal++, Deskflow, Network Displays, KDE Connect) | perangkat lunak bebas (GPL/LGPL/MIT) | **dipasang dari repo resmi** Fedora/RPM Fusion/Flathub |
| **Fitur PowerTools Winux Pro ($35)** — Control Panel ala Windows | fitur perangkat lunak | **dibangun ulang** sebagai PowerTools 8 halaman, gratis |
| **Artwork & wallpaper Pro** | karya berhak cipta milik vendor | **dibuat sendiri** secara prosedural (`tools/gen-assets.py`) |
| **ISO berbayar Winux Pro / Zorin OS Pro**, termasuk mirror pihak ketiga (`hclcdev12/Zorin-OS-Pro`) | produk berbayar; mirror tidak memberi lisensi | **tidak diunduh, tidak diekstrak, tidak disebar ulang** |
| **Layanan support berbayar** | jasa | diganti verifikasi otomatis + laporan CI |

Kesimpulan: **fungsionalitas penuh tercapai tanpa lisensi**, dengan memasang perangkat
lunak bebas dari sumber resminya. Yang tidak dilakukan adalah mengambil aset/produk
berbayar orang lain — itu pelanggaran lisensi, bukan "unlock".

---

## 2. Profil aktivasi

| Profil | Isi | Kira-kira |
|---|---|---|
| `core` | shell RAPort, tema, panel, layout, PowerTools, browser, arsip, Wine dasar, Flatpak, phone link | ~15 paket |
| `pro` | core + LibreOffice/ONLYOFFICE, rclone (OneDrive), Steam/MangoHud/GameMode, codec, OBS/GIMP/Inkscape | ~35 paket |
| `creative` | pro + seluruh suite produksi (Kdenlive, Blender, Ardour, Inkscape, GIMP) + produktivitas (Planify, Xournal++, Deskflow, Network Displays) | ~45 paket |
| `enterprise` | core + pro + AD/SSSD, firewalld, Timeshift/restic/borg, ZFS/Btrfs snapshot, xrdp/FreeRDP, SSH, WireGuard/OpenVPN, TPM/FIDO2/smartcard, Cockpit | ~55 paket |
| `full` *(default)* | **gabungan semua di atas** | ~58 paket + 4 Flatpak |

```bash
sudo raport-full --list             # katalog lengkap: tier, id fitur, paket
sudo raport-full --dry-run          # rencana yang sudah di-resolve, tanpa instal
sudo raport-full --profile creative # subset
sudo raport-full --no-flatpak       # hanya paket RPM
sudo raport-full --no-rpmfusion     # tanpa Steam/MangoHud/codec
sudo raport-full --nvidia           # + akmod-nvidia (opt-in, butuh reboot)
sudo raport-full --yes --notify     # tanpa konfirmasi, kirim notifikasi desktop
```

---

## 3. Yang diaktifkan, dipetakan ke fitur Winux / Zorin

### 3.1 Shell & tampilan

| Kemampuan | Padanan Winux / Zorin | Artefak di repo |
|---|---|---|
| Taskbar Windows 11 + Start menu | Winux Win11 shell / Zorin *Windows 11-like* (Pro) | `config/xfce4/...`, `theme/RAPort-Win11*` |
| 12 layout desktop | Zorin Appearance — 4 Core + 8 Pro | `scripts/raport-layout.sh` |
| PowerTools (Settings ala Win11) | Winux PowerTools (Pro $35) | `apps/powertools/raport-powertools.py` (8 halaman) |
| Katalog 33 fitur + status terpasang | Winux feature list | `apps/powertools/features.json` |
| 6 keluarga tema + 6 aksen + 4 wallpaper | Zorin Appearance colours / Winux themes | `tools/gen-assets.py` |

### 3.2 Aplikasi & kompatibilitas

| Kemampuan | Padanan | Sumber paket |
|---|---|---|
| Menjalankan `.exe` / `.msi` | Winux Wine, Zorin Windows App Support | `wine`, `winetricks`, `cabextract` + aksi Thunar |
| Sandbox aplikasi Windows | Winux WinBoat | Flatpak `com.usebottles.bottles` |
| Office | Winux ONLYOFFICE, Zorin LibreOffice | `libreoffice*` + Flatpak `org.onlyoffice.desktopeditors` |
| Browser | Winux Edge/Chrome | `firefox` (satu browser saja, Chromium tidak dipakai) |
| Arsip 7z/RAR | Winux 7-Zip | `p7zip`, `p7zip-plugins`, `unrar`, `file-roller` |
| OneDrive | Winux OneDrive GUI | `rclone` + template PowerTools |
| Unduh video 4K | Winux 4K Video Downloader | `yt-dlp` |
| Phone link | **Zorin Connect** (kelas GSConnect) | `kdeconnectd`, `kde-connect-cli` |
| Aplikasi Android | Winux Play Store | `waydroid` (butuh modul kernel; dilaporkan bila gagal) |

### 3.3 Suite kreatif & produktivitas (isi paket "Pro" Zorin, gratis)

`kdenlive` · `blender` · `ardour8` · `gimp` · `inkscape` · `planify` · `xournalpp` ·
`deskflow` · `gnome-network-displays`

### 3.4 Gaming & media

`steam` · `mangohud` · `gamemode` · `goverlay` · Flatpak `com.heroicgameslauncher.hgl` ·
`vlc` · `ffmpeg` · `gstreamer1-plugins-ugly` · `gstreamer1-plugins-bad-freeworld` ·
`obs-studio` (butuh RPM Fusion)

### 3.5 Enterprise & keamanan

`realmd`, `sssd`, `adcli`, `krb5-workstation`, `oddjob-mkhomedir`, `samba-common-tools`
(domain AD) · `firewalld`, `firewall-config` · `timeshift`, `restic`, `borgbackup`,
`deja-dup`, `snapper`, `btrfs-progs`, `zfs-fuse` · `xrdp`, `freerdp`, `openssh-server`,
`wireguard-tools`, `openvpn` · `tpm2-tools`, `fido2-tools`, `pcsc-lite`, `opensc` ·
`cockpit`, `cockpit-machines`, Flatpak `io.missioncenter.MissionCenter`

---

## 4. Satu klik dari desktop (bukan cuma terminal)

Tiga jalur, semuanya memanggil mesin yang sama (`installer/raport-full.sh`):

1. **Menu aplikasi → "RAPort Full Setup"** (`assets/apps/raport-full-setup.desktop`)
   → menjalankan `pkexec /usr/local/bin/raport-full --yes --notify` di terminal.
2. **PowerTools → Apps & Features → "Activate everything"** — kartu paling atas,
   meminta kata sandi lewat polkit, progres ke `/var/log/raport-full.log`.
3. **Terminal:** `sudo raport-full`.

---

## 5. Cara kerja internal

```
apps/powertools/features.json      ← satu-satunya sumber kebenaran (33 fitur)
        │
        ├── PowerTools (GUI)       membaca tier + packages, tombol install per fitur
        ├── installer/install.sh   dnf saja, profil core/pro/enterprise
        └── installer/raport-full.sh
                 │
                 ├── resolver python: tier → PKG dnf / PKG flatpak / FEAT
                 ├── RPM Fusion (free+nonfree) bila belum ada
                 ├── satu transaksi dnf --skip-unavailable (fallback: satu per satu)
                 ├── Flathub: `flatpak install --noninteractive` per app
                 ├── shell: scripts/apply-profile.sh --system
                 ├── layout: raport-layout win11
                 └── state: features-state.json → PowerTools menandai "Installed"
```

Karena CLI, GUI, dan dokumentasi membaca berkas yang sama, tidak mungkin ada
"fitur yang ada di dokumen tapi tidak ada di skrip" — dan `tools/check-docs.py` di CI
menggagalkan build kalau angka di dokumen menyimpang dari kode.

---

## 6. Setelah aktivasi

```bash
raport-layout --list          # 12 layout, lihat yang aktif
raport-layout macos           # coba layout lain
raport-powertools --page layouts
xfce4-panel -r                # kalau taskbar belum berubah
systemctl status firewalld    # layanan yang diaktifkan
code ~/.config/raport-os/     # state & preferensi
```

Log lengkap: `/var/log/raport-full.log` (atau `$TMPDIR/raport-full.log` bila tidak root).

---

## 7. Pemecahan masalah

| Gejala | Penyebab umum | Solusi |
|---|---|---|
| "skipped (not available)" untuk Steam/MangoHud/codec | RPM Fusion belum aktif | `sudo dnf install https://download1.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm` lalu ulangi |
| Flatpak gagal | `flatpak` belum ada / remote Flathub diblokir | `sudo dnf install flatpak && flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo` |
| `waydroid` gagal | butuh modul kernel (`binder`) + repo COPR | lewati; bukan bagian profil wajib |
| Taskbar tidak berubah | panel belum di-restart | `xfce4-panel -r` atau logout/login |
| Layout tidak berubah | `xfconf` tidak menulis | pastikan tidak ada `dbus` yang mati: `dbus-send --session --dest=org.xfce.Xfconf ...` |
| PowerTools tetap "Available" | state belum ditulis | jalankan ulang `sudo raport-full --profile full` (idempoten) |

Skrip **idempoten**: paket yang sudah terpasang dilewati, jadi aman dijalankan berkali-kali.

---

## 8. Verifikasi di CI

Setiap push menjalankan urutan berikut pada container **Fedora 45** sungguhan:

1. `tools/check-docs.py` — angka di README/laporan/dokumen ini harus cocok dengan kode.
2. `installer/raport-full.sh --list` dan `--dry-run --profile full` — membuktikan
   resolver menghasilkan rencana yang benar (paket dnf vs Flatpak terpisah tepat).
3. `installer/install.sh --list` — katalog tier tetap konsisten.
4. Instal shell + `verify-profile.sh` (**32 PASS · 0 FAIL · 2 WARN**).
5. Boot XFCE di Xvfb → **19 screenshot** → galeri + laporan ikut ter-commit.

Artinya: skrip yang Anda klik di laptop adalah skrip yang sama yang dirender dan diuji
di setiap build.

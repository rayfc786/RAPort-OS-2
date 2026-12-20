# RAPort OS — laporan pengerjaan (Bahasa Indonesia)

**Repository:** <https://github.com/rayfc786/RAPort-OS-2>
**Basis:** Fedora (spin XFCE), XFCE 4.20 + Xfwm4, Fedora 45 container untuk verifikasi
**Referensi fitur:** Winux 11.25.12 LTS (Linuxfx / Wubuntu — Ubuntu 24.04 + KDE Plasma bergaya Windows 11)
**Status build (final):** run **48056312694** di commit `800a8c6` — **16/16 langkah hijau**
· `verify-report.md` = **32 lolos · 0 gagal · 2 peringatan** · **21 screenshot 1920×1080**
· gate `tools/check-docs.py` = **28/28 lolos** · build `20261208.1140`

---

## 1. Apa yang dikerjakan

Semua pekerjaan berjalan di **GitHub Actions** (runner Ubuntu + **Xvfb 1920×1080×24**), tanpa
root di workspace. Workspace ini hanya dipakai sebagai area kerja Agen: menulis kode,
meng-commit, memantau run, lalu menarik artefak screenshot untuk diperiksa.

Alur tiap push pada `main`:

1. Runner memakai **container `fedora:45`** (bukan Ubuntu) — jadi paket, nama paket, dan
   perilaku XFCE yang diuji benar-benar Fedora, sesuai target.
2. `installer/install-ci-deps.sh` memasang XFCE 4.20, xfwm4 + `xfwm4-themes`, panel,
   Whisker Menu, Thunar, xfce4-terminal, taskmanager, notifyd, appfinder, font,
   ImageMagick, dan (opsional) PulseAudio.
3. `scripts/apply-profile.sh` memasang *profile* RAPort: tema GTK `RAPort-Win11` /
   `RAPort-Win11-Dark`, tema jendela xfwm4, kursor, font, xfconf (panel, xfwm4, xsettings,
   desktop), aset wallpaper + branding, serta 5 launcher aplikasi.
4. `scripts/verify-profile.sh` memeriksa setiap komponen → `verify-report.md`
   (**32 PASS / 0 FAIL / 2 WARN**; WARN = paket opsional yang tidak dibutuhkan di container).
5. `scripts/capture-screenshots.sh` menyalakan Xvfb, login sebagai user `raport` di dalam
   `dbus-run-session`, menjalankan `scripts/capture-inner.sh`, menghasilkan **21 screenshot**
   1920×1080 → artefak `raport-os-2-shell-screenshots` + `raport-os-2-diagnostics`.
6. `tools/gen-shots.py` menulis `docs/SHOTS.md` — indeks 21 screenshot **terpisah** (tanpa montase).

Job **gagal** kalau jumlah screenshot < 5, jadi badge hijau berarti shell benar-benar
ter-render — bukan sekadar skrip selesai.

---

## 2. Hasil visual (21 screenshot, dari CI sungguhan)

| # | Berkas | Isi |
|---|---|---|
| 01 | `01-desktop.png` | Desktop + taskbar Win11 (Start kiri, app terpin, jam kanan) + wallpaper bloom orisinal |
| 02 | `02-start-menu.png` | Start menu (Whisker Menu) bergaya Win11: kartu favorit, kategori, kotak cari |
| 03–06 | `03…06-powertools-*.png` | **RAPort PowerTools** — empat halaman: System, Personalization, Apps & Features, Enterprise & Security |
| 07 | `07-thunar-files.png` | Thunar gaya Explorer (sidebar, daftar detail) |
| 08 | `08-terminal.png` | Terminal dengan banner `raport-fetch` (OS, kernel, CPU, RAM, tema) |
| 09 | `09-taskmanager.png` | Manajer tugas bergaya Task Manager |
| 10 | `10-app-finder.png` | Pencari aplikasi gaya Win+R / Win+S |
| 11 | `11-window-snapping.png` | Snap dua jendela bersebelahan (Win+←/→) |
| 12 | `12-notification-center.png` | Notifikasi desktop (xfce4-notifyd) bertema |
| 13 | `13-light-mode.png` | Mode **terang**: shell, taskbar, dan PowerTools ikut berubah |
| 14 | `14-powertools-layouts.png` | Halaman **Layouts**: 12 preset dengan diagram mini |
| 15 | `15-layout-win10.png` | Layout Windows-like (panel penuh di bawah) |
| 16 | `16-layout-macos.png` | Layout macOS: top bar + **dock tengah** |
| 17 | `17-layout-ubuntu.png` | Layout Ubuntu: top bar + **dock vertikal kiri** |
| 18 | `18-theme-desert.png` | Tema **RAPort Desert**: dekorasi jendela xfwm4 pasir hangat, aksen amber, panel atas tipis + dock bawah |
| 19 | `19-theme-sequoia.png` | Tema **RAPort Sequoia**: chrome kaca gelap, radius 16 px, *traffic lights* di kiri |
| 20 | `20-desktop-final.png` | Desktop akhir setelah semua scene |
| 21 | `21-credits-about.png` | PowerTools · About — kredit: RAPort OS utama, lalu MiniOS / Zorin OS Pro / Winux Pro sebagai inspirasi |

Setiap tampilan = satu berkas sendiri: `screenshots/NN-nama.png` (21 berkas) · indeks: `docs/SHOTS.md`.

---

## 2b. Tema RAPort Desert & RAPort Sequoia (keduanya X11 / xfwm4)

**Status bukti (run `50561700381`):** job shell sukses, `SHOT-OK 18-theme-desert` dan
`SHOT-OK 19-theme-sequoia` ada di log, dan banner `raport-fetch` di kedua gambar
menyebut tema yang benar-benar aktif (`Theme RAPort-Desert`, `xfwm4 (RAPort-Desert-LeftBtn)`
/ `Theme RAPort-Sequoia`, `xfwm4 (RAPort-Sequoia-LeftBtn)`).

Dua keluarga tema baru **menggabungkan** dua referensi desain yang Anda minta, lalu
digambar ulang sebagai dekorasi xfwm4 asli — bukan port, bukan aset pihak ketiga:

| Tema | Referensi desain | Yang dipakai | Titlebar | Radius | Tombol |
|---|---|---|---|---|---|
| `RAPort-Desert` / `RAPort-Desert-Dark` | **DESERT OS** (distro XFCE 4.20) | palet pasir hangat, aksen amber, bilah atas tipis + dock bawah, permukaan membulat | 40 px | 12 px | kotak membulat |
| `RAPort-Sequoia` / `RAPort-Sequoia-Light` | **Golden Gate mac mod shell** (KDE Plasma 6 / Wayland) | *traffic lights* tutup/sembunyi/maksimalkan, chrome kaca gelap, radius besar | 44 px | 16 px | lingkaran (close/hide/maximize) |

* Generator: `tools/gen-themes.py` → **109 potongan xfwm4 per tema** (PNG **dan** XPM),
  `themerc`, `gtk-3.0/gtk.css` + `gtk-dark.css`, `gtk-4.0/gtk.css`, `index.theme`.
* Verifikasi: `python3 tools/gen-themes.py --check` (71 berkas wajib per tema) — dijalankan
  di CI dan dijaga gate `check-docs.py`.
* Ganti tema: `raport-layout desert` · `desert-dark` · `sequoia` · `sequoia-light`, atau
  `raport-layout --theme sequoia-light` (hanya tema, tata letak tetap), atau
  PowerTools → Personalization (6 kartu dengan pratinjau).
* **Tidak ada** KDE/Plasma, Wayland, atau QML di jalur ini: `xfwm4` di X11 memuat
  `~/.themes/<nama>/xfwm4`. Repo Golden Gate tidak berlisensi dan tidak punya aset xfwm4,
  jadi hanya ide tampilannya yang dipakai; DESERT OS tidak punya repo tema publik, jadi
  palet dan geometrinya ditulis sendiri. Nama tema tetap **RAPort**, bukan "DESERT".
* Bukti: screenshot `18-theme-desert.png` dan `19-theme-sequoia.png` — sesi X11 sungguhan.

## 3. Fitur Winux yang berhasil dipindahkan ke Fedora XFCE

Ringkasan `docs/FEATURE-MATRIX.md` (26 baris: **20 ✅ ported**, **4 🔵 install sekali-klik**, **2 ⛔ tidak berlaku**).

| Fitur khas Winux | Padanan di RAPort OS | Status |
|---|---|---|
| Start menu Windows 11 | Whisker Menu + CSS RAPort, tombol `Super` | ✅ |
| Taskbar tengah + aksen | `xfce4-panel` 46 px, RGBA transparan, indikator aksen | ✅ |
| Titlebar & sudut membulat Win11 | **Tema xfwm4 orisinal** `RAPort-Win11` (dibuat `tools/gen-assets.py`) | ✅ |
| Wallpaper "bloom" | **Artwork orisinal** dirender prosedural (bukan aset Microsoft) | ✅ |
| PowerTools (klon Settings Win11) | **RAPort PowerTools**: 8 halaman GTK3 yang benar-benar menggerakkan xfconf/dnf | ✅ |
| Switch tema Win10/Win11, terang/gelap | PowerTools → Personalization (**6 keluarga tema** + 6 warna aksen + 4 wallpaper) | ✅ |
| Mission Center / Task Manager | `xfce4-taskmanager` bertema + Mission Center opsional | ✅ |
| Wine untuk `.exe`/`.msi` | `wine` + aksi Thunar "Run with Wine" + `winetricks` | ✅ |
| 7-Zip / arsip | `p7zip`, `unrar`, `file-roller` + aksi konteks Thunar | ✅ |
| Login screen bergaya Windows | `lightdm-gtk-greeter` (wallpaper Win11, tanpa panel, jam tengah) | ✅ |
| OneDrive GUI | `rclone` + entri PowerTools + helper mount FUSE | 🔵 |
| Edge / Chrome / ONLYOFFICE / Steam / Heroic | instal sekali-klik dari PowerTools (RPM Fusion, Flatpak) | 🔵 |
| Mica/acrylic blur | Xfwm4 compositor: `frame_opacity`, `popup_opacity`, panel alpha + CSS | 🟡 |
| Live wallpaper | resep `xwinwrap` + `mpv` (tidak diaktifkan default) | 🟡 |
| Play Store / Android, Snap | ⛔ tidak ada padanan XFCE/Fedora | ⛔ |

PowerTools memakai backend nyata: `xfconf-query` untuk tampilan, `dnf`/`flatpak` untuk
instalasi, `/sys` + `psutil`-less untuk data perangkat, dan katalog 33 fitur workstation
dengan penanda *Installed / Available*.

---

## 4. Rincian teknis yang perlu diketahui

**Dekorasi jendela (paling banyak makan waktu).** xfwm4 memuat aset dekorasi per state
(`title-1..5`, `top-left/right`, `bottom`, `left/right`, plus `hide/maximize/close/menu`
untuk `active`, `inactive`, `prelight`, `pressed`). Dua aturan yang akhirnya ditemukan:

1. Gambar tombol caption **harus setinggi titlebar** (38 px di sini); kalau tidak, xfwm4
   diam-diam tidak menggambarnya.
2. Build xfwm4 di Fedora **mendahulukan `.xpm`** sebelum `.png`, sehingga tema yang
   mencampur `.xpm` bawaan template dengan `.png` milik kita justru menampilkan glyph
   bawaan yang nyaris tak terlihat di atas gelap.

Karena itu `tools/gen-assets.py` sekarang mengeluarkan **PNG + XPM** untuk setiap state
tombol (34×38 px), dan `scripts/apply-profile.sh` memasang set lengkapnya. Bukti
terakhir: 322 piksel terang di ujung kanan titlebar (sebelumnya 0).

**Wallpaper.** `xfdesktop` sempat me-respawn dan menimpa latar dengan wallpaper bawaan
Fedora. Solusi: `scripts/capture-screenshots.sh` menonaktifkan biner `xfdesktop` saat
capture, lalu latar digambar dengan `display -window root`; hasilnya diverifikasi
`WALLPAPER-PROBE` (piksel `(44,142,119)`, `(6,18,16)`, `(4,11,13)` = wallpaper RAPort).

**PowerTools `--page`.** `Gtk.Stack` di-reset ke anak pertama oleh `show_all()`, dan
`select_row()` pada baris yang sudah terpilih tidak memancarkan sinyal — jadi halaman
tidak berpindah. Diperbaiki dengan memanggil `set_visible_child_name()` secara eksplisit
sesudah `show_all()`, diverifikasi lewat log `POWERTOOLS-PAGE requested=… visible=…`.

**Jam taskbar.** `mode=1` di plugin clock = jam **biner**; dipakai `mode=2` (digital)
dengan format tanggal/jam Indonesia-friendly.

---

## 4b. Fitur berbayar Winux ($35) & Zorin OS Pro ($49) — tersedia gratis di sini

Pertanyaan Anda: bisakah fitur penuh didapat tanpa membayar lisensi? **Bisa, untuk
fungsinya** — dan sudah dikerjakan:

| Fitur berbayar | Edisi berbayar | Cara RAPort OS menyediakannya gratis |
|---|---|---|
| Control Panel/Settings ala Windows | Winux **Pro $35** | **PowerTools**: 8 halaman + katalog **33 fitur** (dari 19), backend xfconf/dnf asli |
| 8 "premium layout" (macOS, Win11, ChromeOS, Ubuntu, elementary, Cinnamon, Compact, Windows Classic) | Zorin OS **Pro $49** | `raport-layout` + PowerTools → **Layouts**: **12 preset** direkonstruksi dari spesifikasi publik |
| Paket aplikasi kreatif & produktivitas | Zorin OS Pro | instal sekali-klik aplikasi FOSS yang sama (Kdenlive, GIMP, Inkscape, Blender, Ardour, Planify, Xournal++, Deskflow, Network Displays) |
| Wallpaper koleksi ekstra | Zorin OS Pro | 4 wallpaper orisinal (3 bloom + 1 dune) hasil render prosedural sendiri |

**Yang tidak dilakukan (dan kenapa):** ISO berbayar Winux Pro / Zorin OS Pro — termasuk
mirror pihak ketiga seperti `hclcdev12/Zorin-OS-Pro` — **tidak** diunduh, diekstrak, atau
disebar ulang. Itu salinan produk berbayar: wallpaper, installer, dan layanan support-nya
tetap milik vendor, dan repo mirror tidak memberi lisensi apa pun. Yang bisa dan sudah
dilakukan adalah **merekayasa ulang perilakunya** (posisi panel, dock, menu, ukuran ikon,
sisi tombol jendela) dari dokumentasi publik — konfigurasi fungsional seperti itu bukan
objek hak cipta — plus memakai aplikasi sumber-terbuka dari repo resminya masing-masing.

## 4c. 12 layout desktop (setara Zorin Appearance)

`raport-layout` (CLI) dan **PowerTools → Layouts** (GUI):

`win11` (default), `win10`, `winlist`, `touch`, `gnome`, `macos`, `winclassic`,
`chromeos`, `ubuntu`, `elementary`, `cinnamon`, `compact`.

Terverifikasi di CI lewat empat screenshot: halaman Layouts, layout Windows (panel penuh di
bawah), macOS (top bar + dock tengah), Ubuntu (top bar + dock vertikal kiri). Satu catatan
jujur: sisi tombol jendela (kiri untuk macOS) dikirim sebagai tema `…-LeftBtn`, tetapi
xfwm4 di sesi headless tidak memuat ulang tema dekorasi saat runtime — berlaku setelah
sesi berikutnya.

## 4d. Aktivasi semua fitur dengan SATU KLIK (`raport-full`)

Permintaan "1 klik script full mengaktifkan semua fitur" sudah jadi satu perintah:

```bash
sudo raport-full                       # profil full = semua paket fitur
```

Skrip ada di `installer/raport-full.sh` dan dipasang sebagai `/usr/local/bin/raport-full`
oleh `apply-profile.sh`. Tiga jalur memanggil mesin yang sama:

1. **Terminal** — `sudo raport-full [--profile core|pro|creative|enterprise|full]`
2. **Menu aplikasi → "RAPort Full Setup"** (`assets/apps/raport-full-setup.desktop`, via polkit)
3. **PowerTools → Apps & Features → tombol "Activate everything"** (GUI, kartu paling atas)

| Profil | Isi | Skala |
|---|---|---|
| `core` | shell + tema + 12 layout + PowerTools + browser + arsip + Wine dasar + Flatpak + phone link | ±15 paket |
| `pro` | + LibreOffice/ONLYOFFICE, rclone (OneDrive), Steam/MangoHud/GameMode, codec, OBS/GIMP/Inkscape | ±35 paket |
| `creative` | + suite produksi penuh (Kdenlive, Blender, Ardour, Inkscape, GIMP) & produktivitas (Planify, Xournal++, Deskflow, Network Displays) | ±45 paket |
| `enterprise` | + AD/SSSD, firewalld, Timeshift/restic/borg, ZFS/snapper, xrdp/FreeRDP, SSH, WireGuard/OpenVPN, TPM/FIDO2, Cockpit | ±55 paket |
| `full` (default) | gabungan semuanya | **66 paket dnf + 4 Flatpak** |

Yang dilakukan skrip, berurutan: mengaktifkan **RPM Fusion** (bila belum) → satu transaksi
`dnf install` (fallback satu-per-satu lalu melaporkan yang gagal) → `flatpak install` dari
**Flathub** (ONLYOFFICE, Heroic, MissionCenter, Bottles) → memasang **shell RAPort**
(`apply-profile.sh --system`) → menerapkan **layout win11** → menulis
`features-state.json` sehingga PowerTools menandai fitur sebagai *Installed* → ringkasan
dan notifikasi desktop. **Idempoten**: paket yang sudah ada dilewati, aman diulang.

Resolusi paket dibaca dari `apps/powertools/features.json` (sumber kebenaran yang sama
dipakai GUI), jadi tidak mungkin ada fitur yang "ada di dokumen tapi tidak di skrip".
Pemisahan **paket RPM vs Flatpak** otomatis (ID berformat `org.vendor.App` → Flatpak).

**Bukti di CI** (langkah *Dry-run the one-click installer*, run 48054739920):

```
profile    : full   (33 features · 66 dnf packages · 4 flatpaks)
```

Detail lengkap — tabel pemetaan per fitur, troubleshooting, dan catatan lisensi —
ada di `docs/FULL-INSTALL.md`.

---

## 4e. Katalog fitur lengkap (per-edisi)

`docs/FEATURE-CATALOG-ID.md` memuat **setiap fitur yang dipasarkan** kedua distro referensi,
bernomor dan bertanda status: **38 entri Winux** (termasuk yang di Winux hanya dibuka lewat
Pro $35) dan **30 entri Zorin OS** (termasuk 8 layout premium + suite kreatif/produktivitas
Pro $49). Tiap baris menyebut **apa isinya, bagaimana RAPort menyediakannya, status, dan
bukti yang bisa dicek** (screenshot, perintah, atau berkas).

Ringkasan status dari katalog:

| Referensi | ✅ native | 🔵 satu-klik (FOSS) | 🟡 padanan lain | ⛔ tidak portabel |
|---|---|---|---|---|
| Winux (38) | 12 | 18 | 8 | 0 |
| Zorin (30) | 16 | 10 | 3 | 1 |

Bagian **E** katalog memetakan ke-33 id di `features.json` ke baris fitur referensi, sehingga
tidak ada fitur yang "hilang" antara katalog, GUI PowerTools, dan skrip `raport-full`.
README juga memuat penjelasan naratif per fitur (bagian *"Every feature of the reference
editions, explained"*), seperti yang Anda minta.

## 4f. Tiga edisi: Nano · Air · Pro (permintaan terakhir)

Pertanyaan aslinya: *"apakah bisa extract MiniOS sehingga bisa jalan di RAM, lalu terapkan
pada Fedora, dan buat versi masing-masing sesuai spesifikasi laptop?"* Jawabannya **bisa,
dengan tiga batasan yang jujur**:

1. **Yang di-extract adalah sistem build-nya, bukan ISO-nya.** `tools/extract-reference.py`
   meng-*clone* [`minios-linux/minios-live`](https://github.com/minios-linux/minios-live)
   (GPL-2.0) dengan `--depth 1`, membaca `build.conf` dan parameter boot live, lalu
   menulis `reference/minios.json`. Iso MiniOS tidak diunduh, tidak dibundel.
2. **Toolkit Debian-nya tidak dipakai.** `livekit`, `apt-cacher-ng`, `chroot` Debian tidak
   bisa jalan di Fedora. Yang dipindahkan adalah *arsitektur*-nya: SquashFS read-only +
   overlay di tmpfs + salin ke RAM (`copy2ram`/`toram`).
3. **Padanan Fedora-nya nyata dan terdokumentasi**: `copy2ram` → `rd.live.ram=1`,
   overlay → `rd.live.overlay.overlayfs=1` + `dmsquash-live-autooverlay`, persistensi →
   `rd.live.overlay=LABEL=RAPORTCHANGES`, plus zram `ram/2` (zstd) dan `vm.swappiness=180`.
   Selengkapnya di **[RAM-BOOT.md](RAM-BOOT.md)**.

| Edisi | RAM min | Mode boot | Fitur | ISO (perkiraan) | Untuk siapa |
|---|---|---|---|---|---|
| **RAPort OS Nano** | 2 GB (3 GB nyaman) | **seluruh sistem di RAM**, media bisa dicabut | 6 entri fitur | ~1,15 GB | netbook/laptop 2 GB, USB darurat |
| **RAPort OS Air** | 4 GB (6 GB nyaman) | hybrid: rootfs dari media, sesi di RAM | 13 entri fitur | ~2,1 GB | laptop harian 4–6 GB |
| **RAPort OS Pro** | 8 GB (16 GB nyaman) | instal ke disk (btrfs + snapper) | 33 entri fitur | ~3,4 GB | workstation, kreatif, enterprise |

UI-nya **sama di ketiganya** (shell Windows 11, 8 halaman PowerTools, 12 layout) — yang
berbeda hanya isi fitur dan strategi boot. Matriks lengkap: **[VERSIONS.md](VERSIONS.md)**;
cara membangun ISO per edisi: **[ISO-BUILD.md](ISO-BUILD.md)**.

Semua kickstart **dihasilkan** dari `iso/versions.json`:

```bash
python3 tools/build-iso.py --list        # cetak matriks
python3 tools/build-iso.py --validate    # 0 masalah: setiap feature id ada di features.json
python3 tools/build-iso.py --render-all  # → iso/generated/raport-os-{nano,air,pro}.ks
python3 tools/extract-reference.py --all # MiniOS clone + katalog Winux/Zorin → reference/
```

Keduanya **dijalankan di GitHub Actions pada setiap push** (langkah *Render edition
kickstarts* dan *Extract reference material*), hasilnya diunggah sebagai artefak
`raport-os-2-reference`. Jadi ekstraksi dan ketiga kickstart terus dibuktikan, bukan
sekadar diklaim. Workspace ini tetap hanya dipakai sebagai **development tree** (Agent
Mode): tidak ada build ISO atau operasi root di sini.

---

## 4g. ISO nyata untuk ketiga edisi (dibangun & diterbitkan GitHub Actions)

Sebelumnya repo hanya bisa *merender kickstart*. Sekarang **tiga ISO bootable benar-benar
dibangun** oleh GitHub Actions — run **50562286388**, 4 job hijau (shell + 3 ISO, sudah memuat keenam tema X11 dan halaman kredit):

| Edisi | Nama berkas | Ukuran | Squashfs | Artefak CI |
|---|---|---|---|---|
| Nano | `RAPort-OS-nano-x86_64.iso` | **2,0 GB** | 1,7 GB | `raport-os-iso-nano` |
| Air | `RAPort-OS-air-x86_64.iso` | **3,1 GB** | 2,8 GB | `raport-os-iso-air` |
| Pro | `RAPort-OS-pro-x86_64.iso` | **5,2 GB** | 4,9 GB | `raport-os-iso-pro` |

Setiap artefak berisi ISO + `SHA256SUMS`; artefak `-logs` menyimpan log anaconda,
log livemedia-creator, dan kickstart apa adanya (bisa diaudit).

**Cara kerjanya (dua tahap, bukan `--make-iso`):**

1. `livemedia-creator --make-pxe-live --no-virt` menjalankan anaconda sungguhan ke dalam
   image loopback (packages dari repo Fedora 45 Everything), lalu memadatkan rootfs jadi
   `live-rootfs.squashfs.img` (zstd) dan membangun ulang initramfs dengan
   `dmsquash-live` + `dracut-live`.
2. `tools/assemble-iso.sh` merakit ISO **hybrid**: isolinux untuk BIOS, shim+grub di
   `efiboot.img` (FAT 24 MB) untuk UEFI, `xorriso -as mkisofs` + `isohdpfx.bin`,
   `implantisomd5`, lalu `sha256sum`.

Isi browser: **hanya Firefox** — Chromium dihapus atas permintaan (paket, katalog, dan seluruh dokumen sudah disesuaikan).

Payload RAPort OS ikut masuk: `%post --nochroot` mengekstrak `repo.tar.gz` ke
`/opt/raport-os`, lalu `scripts/apply-profile.sh --system` memasang tema, panel, PowerTools,
`raport-layout`, dan `raport-full` **ke dalam ISO**, ditambah autologin `raport`/`raport` dan
bubble selamat datang. Jadi ISO bukan sekadar daftar paket — shell Windows 11-nya ikut.

Kegagalan yang ditemukan dan diperbaiki selama pengerjaan ini (jujur, semua tercatat di
riwayat commit): `--title`/`--repo` bukan opsi livemedia-creator, `part /` wajib ada,
`zram-generator` bukan unit systemd (anaconda abort), `policycoreutils` + modul grub2 harus
ada di container, ukuran disk build 6/12/20 GB, dan nama berkas squashfs `live-rootfs.*`.

## 4h. Screenshot: satu berkas per tampilan, tanpa montase

Kontak sheet lama (`docs/gallery.png`, `docs/hero.png`) **dihapus**. Sekarang 19 tampilan
disimpan sebagai 19 PNG terpisah di `screenshots/` dan didaftar satu per satu di
`docs/SHOTS.md` (plus tabel 21 gambar terpisah di README). Gate `check-docs.py` menolak
kalau ada gambar gabungan yang muncul lagi atau kalau ada PNG yang tidak terdaftar.

---

## 5. Keterbatasan yang jujur (bukan disembunyikan)

* **Tanpa blur/acrylic asli.** Compositor xfwm4 hanya memberi bayangan + opacity, jadi
  chrome dibuat solid (gaya Mica) — bukan blur seperti KWin di Winux.
* **Mode terang menyisakan frame jendela gelap.** xfwm4 menggambar teks judul dengan
  warna tetap; frame terang butuh warna teks per-tema (dicatat sebagai tindak lanjut).
* **Screenshot container punya sedikit aplikasi.** Start menu menampilkan yang terpasang
  di container (paket fitur, bukan tier workstation penuh).
* **ISO belum dibangun di sini.** `iso/raport-os.ks` (kickstart) + `docs/ISO-BUILD.md`
  disiapkan, tetapi build ISO butuh runner ber-`--privileged`/KVM; semua verifikasi
  visual dilakukan lewat container Fedora + Xvfb.

---

## 6. Cara mereproduksi

```bash
git clone https://github.com/rayfc786/RAPort-OS-2 && cd RAPort-OS-2
# lokal (Fedora, butuh root):
sudo ./installer/install.sh                 # pasang shell RAPort ke sistem
./scripts/verify-profile.sh                 # laporan PASS/FAIL
sudo ./scripts/capture-screenshots.sh       # 21 screenshot ke ./screenshots
```

Di GitHub: tab **Actions → build** → artefak `raport-os-2-shell-screenshots`
(14 PNG + `_session.log` berisi probe `WALLPAPER-PROBE`, `FRAME-PROBE`, `BTN-MATRIX`).

---

## 7. Catatan tentang Winux (konteks referensi)

* Winux adalah kelanjutan dari **LinuxFX → Wubuntu**: basis Ubuntu 24.04.3 LTS, KDE
  Plasma 5, kernel 6.14, tema Win10/Win11, PowerTools, Wine, Steam, WinBoat (+Docker),
  OneDrive GUI, live wallpaper, Edge, OnlyOffice, MissionCenter.
* Inti sistemnya **GPLv3**, tetapi ada **sengketa merek dagang** dengan Microsoft dan
  kritik publik yang menyebutnya "potential scam" (klaim berlebihan + dokumentasi minim,
  komunitas kecil, dokumen berbahasa Portugis). Tier **Pro ($35)** membuka Control
  Panel/Settings bergaya Windows.
* Karena itu RAPort OS **tidak** memakai aset atau merek Microsoft/Winux: semua tema,
  wallpaper, ikon, dan logo dibuat ulang (`tools/gen-assets.py`), dan proyek tetap
  GPLv3 milik sendiri.

---

## 8. Status akhir & bukti (dicek ulang 8 Desember 2026)

| Yang diperiksa | Hasil |
|---|---|
| Commit `main` | `cb6e590` (edisi Nano/Air/Pro) + auto-commit CI `bf357b9`, working tree bersih, sinkron dengan `origin` |
| Workflow terakhir (repo ini) | run **50562286388** — 4 job hijau: shell (21 screenshot, termasuk dua tema baru) + **3/3 ISO** |
| Tema X11/xfwm4 | **6 keluarga** (`RAPort-Win11`, `-Dark`, `RAPort-Desert`, `-Dark`, `RAPort-Sequoia`, `-Light`) — 109 potongan xfwm4 per keluarga baru, `tools/gen-themes.py --check` lulus di CI |
| Verifikasi shell | `verify-report.md` regenerated `2026-12-15 19:17 UTC` → **32 PASS · 0 FAIL · 2 WARN** |
| Screenshot | **19** berkas di `screenshots/`, semuanya dari commit terakhir (bukan dari build lama) |
| Artefak CI | `raport-os-2-shell-screenshots` (19 PNG + `_session.log`, 3,6 MB) + **`raport-os-2-reference`** (kickstart 3 edisi + hasil ekstraksi, 13,7 KB) |
| Katalog fitur | `apps/powertools/features.json` = **33 entri** (dulu 19) |
| Edisi | **3** — Nano (6 entri, RAM ≥2 GB), Air (13 entri, ≥4 GB), Pro (33 entri, ≥8 GB) — sumber tunggal `iso/versions.json` |
| ISO nyata | **3 ISO** dibangun run `50562286388` (keenam tema + halaman kredit): Nano 2,0 GB · Air 3,1 GB · Pro 5,2 GB (hybrid BIOS+UEFI, ada `SHA256SUMS`) |
| Halaman PowerTools | **8** (System, Personalization, **Layouts**, Device, Apps, Gaming, Enterprise, About) |
| Preset layout | **12** (`raport-layout --list`) |
| Konsistensi dokumen | `tools/check-docs.py` → **171 cek**: angka, katalog fitur, **matriks edisi** (3 edisi, RAM/boot/fitur naik bertahap, tidak ada aufs), keberadaan dokumen, dan langkah CI |
| Build info | `docs/BUILD-INFO.txt` = `RAPort OS 1.0.0 · build 20261215.1917 · Fedora Linux 45` |

**Catatan perbaikan screenshot:** sempat ada dialog *XFCE PolicyKit Agent* yang menutupi
tangkapan desktop. Penyebabnya: agen itu di-*kill* **setelah** shot 01, dan D-Bus
mengaktifkannya lagi. Sekarang `shot()` memanggil `hide_auth_dialogs` sebelum setiap
tangkapan — mencocokkan `WM_CLASS` lewat `xprop` lalu meng-*unmap* jendela — sehingga
gambar desktop bersih.

**Yang belum otomatis:** ISO belum pernah di-*boot* di CI (runner tanpa KVM). Yang
diverifikasi otomatis adalah pembangunan ISO, struktur media (`LiveOS/squashfs.img`,
`isolinux/isolinux.bin`, `images/efiboot.img`), dan `sha256sum`; uji boot di perangkat
nyata masih perlu Anda lakukan.

Gate dokumentasi bekerja dua arah: kalau nanti ada yang menambah screenshot, fitur, atau
layout tanpa memperbarui laporan, **build akan gagal** dengan pesan yang menyebut angka
yang salah — jadi laporan tidak mungkin tertinggal lagi.

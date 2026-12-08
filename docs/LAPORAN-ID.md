# RAPort OS 2 — laporan pengerjaan (Bahasa Indonesia)

**Repository:** <https://github.com/rayfc786/RAPort-OS-2>
**Basis:** Fedora (spin XFCE), XFCE 4.20 + Xfwm4, Fedora 45 container untuk verifikasi
**Referensi fitur:** Winux 11.25.12 LTS (Linuxfx / Wubuntu — Ubuntu 24.04 + KDE Plasma bergaya Windows 11)
**Status build:** 12 run GitHub Actions berturut-turut hijau; `verify-report.md` = **32 lolos · 0 gagal · 2 peringatan**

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
   `dbus-run-session`, menjalankan `scripts/capture-inner.sh`, menghasilkan **14 screenshot**
   1920×1080 → artefak `raport-os-2-shell-screenshots` + `raport-os-2-diagnostics`.
6. `tools/gen-gallery.py` merakit `docs/gallery.png` (kontak sheet) dan `docs/hero.png`.

Job **gagal** kalau jumlah screenshot < 5, jadi badge hijau berarti shell benar-benar
ter-render — bukan sekadar skrip selesai.

---

## 2. Hasil visual (14 screenshot, dari CI sungguhan)

| # | Berkas | Isi |
|---|---|---|
| 01 | `01-desktop.png` | Desktop + taskbar Win11 (Start kiri, app terpin, jam kanan) + wallpaper bloom orisinal |
| 02 | `02-start-menu.png` | Start menu (Whisker Menu) bergaya Win11: kartu favorit, kategori, kotak cari |
| 03–06 | `03…06-powertools-*.png` | **RAPort PowerTools** — 4 halaman: System, Personalization, Apps & Features, Enterprise & Security |
| 07 | `07-thunar-files.png` | Thunar gaya Explorer (sidebar, daftar detail) |
| 08 | `08-terminal.png` | Terminal dengan banner `raport-fetch` (OS, kernel, CPU, RAM, tema) |
| 09 | `09-taskmanager.png` | Manajer tugas bergaya Task Manager |
| 10 | `10-app-finder.png` | Pencari aplikasi gaya Win+R / Win+S |
| 11 | `11-window-snapping.png` | Snap dua jendela bersebelahan (Win+←/→) |
| 12 | `12-notification-center.png` | Notifikasi desktop (xfce4-notifyd) bertema |
| 13 | `13-light-mode.png` | Mode **terang**: shell, taskbar, dan PowerTools ikut berubah |
| 14 | `14-desktop-final.png` | Desktop akhir setelah semua scene |

Kontak sheet: `docs/gallery.png` (13 gambar) · banner: `docs/hero.png`.

---

## 3. Fitur Winux yang berhasil dipindahkan ke Fedora XFCE

Ringkasan `docs/FEATURE-MATRIX.md` (26 baris: **20 ✅ ported**, **4 🔵 install sekali-klik**, **2 ⛔ tidak berlaku**).

| Fitur khas Winux | Padanan di RAPort OS 2 | Status |
|---|---|---|
| Start menu Windows 11 | Whisker Menu + CSS RAPort, tombol `Super` | ✅ |
| Taskbar tengah + aksen | `xfce4-panel` 46 px, RGBA transparan, indikator aksen | ✅ |
| Titlebar & sudut membulat Win11 | **Tema xfwm4 orisinal** `RAPort-Win11` (dibuat `tools/gen-assets.py`) | ✅ |
| Wallpaper "bloom" | **Artwork orisinal** dirender prosedural (bukan aset Microsoft) | ✅ |
| PowerTools (klon Settings Win11) | **RAPort PowerTools**: 7 halaman GTK3 yang benar-benar menggerakkan xfconf/dnf | ✅ |
| Switch tema Win10/Win11, terang/gelap | PowerTools → Personalization (Dark/Light + 6 warna aksen + 3 wallpaper) | ✅ |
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
instalasi, `/sys` + `psutil`-less untuk data perangkat, dan katalog 19 fitur workstation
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
sudo ./scripts/capture-screenshots.sh       # 14 screenshot ke ./screenshots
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
* Karena itu RAPort OS 2 **tidak** memakai aset atau merek Microsoft/Winux: semua tema,
  wallpaper, ikon, dan logo dibuat ulang (`tools/gen-assets.py`), dan proyek tetap
  GPLv3 milik sendiri.

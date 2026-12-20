# Kredit — RAPort OS

**RAPort OS** adalah produknya. Nama, kode, tema, PowerTools, sistem edisi, dan pipeline
build-nya milik RAPort OS sendiri. Tiga distro di bawah ini adalah **inspirasi** — bukan
asal-usul kode.

```
                        ┌──────────────────────────────┐
                        │         RAPort OS            │  ← kredit utama
                        │  shell · tema · PowerTools   │
                        │  edisi · ISO · CI            │
                        └──────────────┬───────────────┘
             inspired by               │              inspired by
      ┌───────────────┬────────────────┴────────┬──────────────────┐
      │               │                         │                  │
┌─────▼─────┐  ┌──────▼──────┐          ┌───────▼──────┐   ┌───────▼───────┐
│  MiniOS   │  │ Zorin OS Pro│          │  Winux Pro   │   │ Fedora Linux  │
│ (GPL-2.0) │  │             │          │              │   │  (basis resmi) │
└───────────┘  └─────────────┘          └──────────────┘   └───────────────┘
   RAM boot      layout & tampilan        fitur & katalog     paket & kernel
```

## 1. Kredit utama — RAPort OS

Semua yang Anda lihat dan pakai di sini adalah hasil kerja RAPort OS:

* shell XFCE bergaya Windows 11 (`theme/RAPort-Win11`, `theme/RAPort-Win11-Dark`) **dan**
  dua keluarga tema baru — `theme/RAPort-Desert`, `RAPort-Desert-Dark`,
  `RAPort-Sequoia`, `RAPort-Sequoia-Light` — semuanya digambar ulang oleh
  `tools/gen-themes.py` untuk X11/xfwm4 (lihat [`THEMES.md`](THEMES.md)),
* panel/taskbar, 12 preset layout (`scripts/raport-layout.sh`),
* PowerTools 8 halaman (`apps/powertools/`), katalog 33 fitur (`features.json`),
* installer satu klik (`installer/raport-full.sh`),
* tiga edisi + ISO yang dibangun di CI (`iso/versions.json`, `tools/build-iso.py`,
  `tools/assemble-iso.sh`), dan tentu saja wallpaper serta ikon yang digambar sendiri.

## 2. Yang menginspirasi

| Sumber | Yang diambil sebagai inspirasi | Yang **tidak** diambil |
|---|---|---|
| **[MiniOS](https://github.com/minios-linux/minios-live)** · GPL-2.0 | Ide *RAM boot*: SquashFS read-only + overlay di tmpfs + `copy2ram`, lalu diterjemahkan ke parameter Fedora (`rd.live.ram=1`, `rd.live.overlay.overlayfs=1`, zram). Arsitektur build-nya **dibaca sebagai sumber GPL-2.0** dan diatribusikan. | Tooling Debian-nya (`livekit`, `apt-cacher-ng`) dan ISO MiniOS tidak dipakai/diunduh. |
| **Zorin OS Pro** | Ide 12 layout desktop (Windows-like, macOS, Ubuntu, GNOME Shell-like, …), panel Appearance, dan paket aplikasi "Pro" (kreatif/produktivitas) sebagai target cakupan fitur. | Tidak ada artwork, tema, ikon, atau paket dari ISO Zorin Pro. Yang dianalisis hanya halaman publik + tabel fitur. |
| **Winux Pro** | Daftar fitur yang membuat Windows terasa "pindah rumah": dukungan aplikasi Windows (Wine), Office, OneDrive, phone link, katalog fitur bergerbang Pro. | Tidak ada ISO, paket, atau aset Winux yang diunduh/disebar. |
| **DESERT OS** (distro XFCE 4.20 berbasis Ubuntu) | Bahasa visual untuk keluarga tema **RAPort Desert**: palet pasir hangat, aksen amber, bilah atas tipis + dock bawah mengambang, sudut membulat 12 px, tipografi rapat. | Tidak ada repo tema publik yang bisa disalin, jadi **tidak ada satu berkas pun** yang diambil — palet dan geometri ditulis sendiri di `tools/gen-themes.py`. Nama "DESERT" tidak dipakai sebagai merek RAPort OS. |
| **[Golden Gate Mac Mod Shell](https://github.com/KGobikrishnan/Goldengate-mac-mod-Theme)** (shell KDE Plasma 6 / Wayland, QML) | Bahasa visual untuk keluarga tema **RAPort Sequoia**: *traffic lights* (tutup / sembunyikan / maksimalkan) di kiri, chrome kaca gelap, radius 16 px, titlebar 44 px. | Repo itu **tidak berlisensi** dan tidak punya aset xfwm4; karena RAPort OS harus berjalan di **X11 + xfwm4**, tidak ada kode QML/C++/Rust, gambar, atau konfigurasi Plasma yang diambil. Hanya ide tampilannya yang dipakai ulang, digambar ulang sebagai dekorasi xfwm4. |

### Catatan soal dua referensi tema

Keduanya **referensi desain, bukan sumber kode**:

* **DESERT OS** — tidak ada theme repo publik; seluruh aset RAPort Desert dibuat
  programatis (PNG + XPM) oleh `tools/gen-themes.py`.
* **Golden Gate** — shell Qt/QML untuk KDE Plasma 6/Wayland tanpa berkas lisensi.
  RAPort OS tetap di X11/xfwm4, jadi yang dipinjam hanya urutan dan warna tombol
  jendela serta proporsi chrome; semuanya digambar ulang dari nol.
* Nama tema selalu **`RAPort-…`**; tidak ada tema bernama "DESERT", "desert-os",
  "Golden Gate" atau "Sequoia" telanjang yang dikirim, dan tidak ada klaim
  afiliasi dengan DESERT OS maupun KGobikrishnan.

## 3. Basis teknis

| Komponen | Kredit |
|---|---|
| Distro dasar | **Fedora Linux** (kernel, anaconda, dnf, SELinux, systemd) |
| Desktop | **Xfce 4.20** (panel, xfwm4, Thunar, Whisker Menu) |
| Live media | `dracut-live`, `dmsquash-live`, `livesys-scripts`, `xorriso`, `syslinux`, GRUB/shim |
| Kompresi | `mksquashfs` (zstd), `zram-generator` |
| Perkakas | GTK3, Python3, `git`, GitHub Actions |

## 4. Merek dagang & afiliasi

Windows dan Microsoft adalah merek dagang Microsoft Corporation. Zorin OS adalah merek
dagang Zorin Group; Winux adalah merek dagang pembuatnya; MiniOS milik proyek MiniOS.
**RAPort OS tidak berafiliasi dengan, tidak disponsori, dan tidak didukung oleh** pihak-pihak
tersebut. Tidak ada aset berhak cipta milik mereka yang dikirim di repo atau di ISO ini;
semua gambar dibuat sendiri secara prosedural (`tools/gen-assets.py`) atau digambar ulang.

## 5. Lisensi

Kode RAPort OS: **GPL-3.0-or-later** (lihat `LICENSE`). Komponen pihak ketiga tetap memakai
lisensinya masing-masing; MiniOS yang jadi rujukan arsitektur berlisensi **GPL-2.0**.

---

*Kredit yang sama juga tampil di dalam sistem operasi: **PowerTools → About → "Lineage —
inspired by three distributions"**, dan itulah isi screenshot `21-credits-about.png` di
`docs/SHOTS.md`.*

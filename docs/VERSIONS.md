# RAPort OS — tiga edisi (Nano · Air · Pro)

Nama produk sekarang **RAPort OS** (repo tetap `RAPort-OS-2` untuk kelanjutan riwayat).
Ketiga edisi memakai **UI yang sama** (tema Windows 11 `RAPort-Win11`, panel, PowerTools,
12 layout) — bedanya **isi fitur** dan **cara boot**, disesuaikan dengan spesifikasi laptop
yang jadi sasaran.

Sumber data (satu tempat, dipakai generator): **`iso/versions.json`** → dirender menjadi
kickstart oleh `tools/build-iso.py`.

| | **RAPort OS Nano** | **RAPort OS Air** | **RAPort OS Pro** |
|---|---|---|---|
| Garis keturunan | MiniOS | MiniOS + Winux | Winux + Zorin + MiniOS |
| RAM minimum | **2 GB** (3 GB nyaman) | **4 GB** | **8 GB** |
| RAM rekomendasi | 3 GB | 6 GB | 16 GB |
| CPU | dual-core 1,6 GHz | quad-core 2,0 GHz | quad-core 2,5 GHz |
| Penyimpanan | **tanpa disk** (USB 8 GB) | 32 GB (atau live USB 16 GB) | 64 GB |
| Cara boot | **seluruh sistem di RAM** (`rd.live.ram=1`) | hybrid: rootfs dari media, sesi di RAM | instal ke disk (btrfs + snapper) |
| Ukuran ISO (**hasil build CI**) | **2,0 GB** | **3,1 GB** | **5,2 GB** |
| Jumlah fitur katalog | **6** | **13** | **33** |
| Layout & tema RAPort | ✅ | ✅ | ✅ |
| PowerTools (8 halaman) | ✅ | ✅ | ✅ |
| Windows app support (Wine) | – | ✅ | ✅ |
| LibreOffice / ONLYOFFICE | – | ✅ | ✅ |
| Phone link (KDE Connect) | – | ✅ | ✅ |
| Media codec + VLC | – | ✅ | ✅ |
| Suite kreatif (Kdenlive/GIMP/Inkscape/Blender/Ardour) | – | – | ✅ |
| Gaming (Steam/Heroic/MangoHud/GameMode) | – | – | ✅ |
| Enterprise (AD, firewalld, backup, remote, Cockpit) | firewall saja | firewall + backup | lengkap |
| Flatpak (Bottles, ONLYOFFICE, MissionCenter) | – | 1 app | 3 app |
| Target khas | netbook/laptop lama, mesin uji, USB darurat | laptop harian 4–6 GB | laptop/desktop kerja & kreatif |

---

## 1. RAPort OS Nano — "hidup di RAM"

Diturunkan dari cara kerja MiniOS: root filesystem SquashFS (zstd) disalin ke tmpfs saat
boot sehingga **media bisa dicabut**, perubahan sesi ditulis ke overlay di RAM, dan swap
terkompresi (zram `ram/2`) menjaga mesin 2 GB tetap responsif.

* Isi: shell RAPort (tema + panel + Whisker + 12 layout), PowerTools, **Firefox** (tanpa
  Chromium), arsip,
  Flatpak dasar, pengunduh (yt-dlp), firewall.
* Tanpa: Office, Wine, suite kreatif, gaming.
* Boot: `rd.live.ram=1 rd.live.overlay.overlayfs=1` — detail di
  **[RAM-BOOT.md](RAM-BOOT.md)**.
* Cocok untuk: laptop 2 GB, netbook, USB pemulihan, mesin presentasi.

## 2. RAPort OS Air — seimbang

Mode **hybrid**: rootfs dibaca dari media (hemat RAM), sesi tetap di RAM; bisa juga
diinstal ke disk 32 GB. Semua fitur "Winux Free" aktif: Windows App Support, Office,
phone link, codec, backup, firewall, OneDrive.

* Isi: semua milik Nano + Wine/winetricks, LibreOffice, codec + VLC, KDE Connect,
  rclone, Timeshift, ONLYOFFICE (Flatpak).
* Cocok untuk: laptop harian 4–6 GB, mahasiswa/kantor, dual-boot dengan Windows.

## 3. RAPort OS Pro — semuanya

Seluruh 33 fitur katalog: apa yang di Winux dibuka lewat **Pro ($35)** dan di Zorin lewat
**Pro ($49)** — PowerTools penuh, 8 layout premium, suite kreatif, produktivitas,
gaming stack, enterprise — tanpa biaya lisensi.

* Isi: semua milik Air + Kdenlive, GIMP, Inkscape, Blender, Ardour, Planify, Xournal++,
  Deskflow, Network Displays, Steam/Heroic/MangoHud/GameMode, Cockpit, AD/SSSD,
  ZFS/snapper, xrdp/FreeRDP, WireGuard.
* Instalasi: Anaconda, btrfs + snapper, SELinux enforcing.
* Cocok untuk: laptop/desktop 8 GB+, pekerja kreatif, admin sistem.

---

## 4. Memilih edisi

```
RAM  2 GB  → Nano   (wajib: sistem hidup di RAM)
RAM  4 GB  → Air    (default; hemat, semua fitur harian)
RAM  8 GB+ → Pro    (semua fitur, termasuk yang berbayar di distro lain)
```

Menaikkan edisi tidak menghapus data: `sudo raport-full --profile <core|pro|creative|enterprise>`
menambah paket fitur ke instalasi yang sudah ada (lihat `docs/FULL-INSTALL.md`).

---

## 5. Unduh ISO yang sudah jadi

Ketiga ISO **sudah dibangun** oleh GitHub Actions (run `50562286388`, build Firefox-only, enam tema shell + halaman kredit) dan tersedia sebagai
artefak — tidak perlu membangun sendiri:

1. Buka **Actions → RAPort OS · build · verify · screenshot → run terbaru** di
   <https://github.com/rayfc786/RAPort-OS-2/actions>.
2. Scroll ke bagian **Artifacts** di bawah ringkasan run.
3. Unduh:
   * `raport-os-iso-nano` → `RAPort-OS-nano-x86_64.iso` (**2,0 GB**) + `SHA256SUMS`
   * `raport-os-iso-air` → `RAPort-OS-air-x86_64.iso` (**3,1 GB**) + `SHA256SUMS`
   * `raport-os-iso-pro` → `RAPort-OS-pro-x86_64.iso` (**5,2 GB**) + `SHA256SUMS`
   * `raport-os-iso-<edisi>-logs` → log anaconda + livemedia-creator + kickstart apa adanya
4. Tulis ke USB (BIOS **dan** UEFI didukung; ISO bersifat hybrid, ada isolinux + EFI shim):

   ```bash
   sha256sum -c SHA256SUMS
   sudo dd if=RAPort-OS-nano-x86_64.iso of=/dev/sdX bs=8M status=progress oflag=sync
   # atau: Fedora Media Writer / Ventoy / balenaEtcher
   ```

5. Boot: di menu isolinux/grub pilih **RAPort OS Nano — live**; masuk otomatis sebagai
   `raport` (tanpa sandi; `sudo` memakai sandi `raport`). Untuk RAM-boot penuh, edisi Nano
   sudah membawa `rd.live.ram=1` — media boleh dicabut setelah sesi hidup.

Artefak disimpan 30 hari per run; build ulang kapan saja dengan
*Run workflow* → `build_iso = true` (atau commit dengan `[iso]` di pesan).

## 6. Membangun / merender ulang

```bash
python3 tools/build-iso.py --list                 # matriks edisi
python3 tools/build-iso.py --validate             # cek fitur vs features.json
python3 tools/build-iso.py --render-all --outdir iso/generated
```

Setiap edisi juga **dibangun jadi ISO nyata** oleh job `iso-build` di GitHub Actions
(`livemedia-creator --make-iso --no-virt` di container Fedora 45 privileged). Artefak:
`raport-os-iso-{nano,air,pro}` berisi `RAPort-OS-<edisi>-x86_64.iso` + `SHA256SUMS`.
Cara memicu dan detail perintahnya: **[ISO-BUILD.md](ISO-BUILD.md) §0**.

Keluaran: `iso/generated/raport-os-{nano,air,pro}.ks` + `cmdline-<edisi>.txt` + salinan
konfigurasi `iso/ram/`. Build ISO sebenarnya (butuh host privileged/KVM) dijelaskan di
`docs/ISO-BUILD.md`; verifikasi otomatis di CI ada di `.github/workflows/build.yml`
(langkah *Render edition kickstarts* dan *Extract reference material*).

## 7. Batas jujur

* ISO dibangun tanpa KVM (`--no-virt`), jadi yang diuji-coba adalah *pembangunan* ISO-nya;
  boot-nya sendiri belum difoto otomatis di CI. Struktur media sudah diperiksa
  (`LiveOS/squashfs.img`, `isolinux/isolinux.bin`, `images/efiboot.img`), tetapi
  **uji boot di perangkat nyata masih tugas Anda**.
* Ukuran di tabel berasal dari ISO yang benar-benar dibangun run `49296443611`, bukan taksiran.
* Nano tidak bisa menjalankan aplikasi Windows atau suite kreatif — itu pilihan desain,
  bukan bug.

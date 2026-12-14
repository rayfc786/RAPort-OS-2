# Bagaimana MiniOS berjalan di RAM — dan cara memindahkannya ke Fedora

Dokumen ini menjawab dua hal: **(1)** mengapa MiniOS bisa hidup di RAM kecil, dan
**(2)** bagaimana teknik itu diterapkan pada **RAPort OS** di atas **Fedora** (bukan
Debian), tanpa kehilangan tema Windows 11 milik kita.

Sumber: repositori pembangun MiniOS `minios-linux/minios-live` (**GPL-2.0**, publik) —
bukan ISO-nya. Yang dipelajari adalah **arsitektur dan parameternya**, lalu
diimplementasikan ulang dengan alat Fedora. Hasil ekstraksi otomatis ada di
`reference/minios.json` (dibuat `tools/extract-reference.py` di GitHub Actions).

---

## 1. Arsitektur MiniOS (apa yang sebenarnya terjadi)

MiniOS memakai **framework linux-live/livekit**, dengan alur build delapan tahap:
`build-bootstrap → build-chroot → build-live → build-modules → build-boot → build-config → build-iso`.

Kuncinya ada empat:

| Komponen | Fungsi | Keterangan dari repo |
|---|---|---|
| **SquashFS berlapis** | root filesystem dipecah jadi modul (mis. `00-core`, `01-xfce`, `02-apps`) yang di-mount read-only | `build-live`/`build-modules` |
| **Overlay (aufs/overlayfs) di tmpfs** | semua perubahan sesi (termasuk `/home`) ditulis ke RAM | tidak menyentuh media |
| **Salin-ke-RAM** | seluruh modul SquashFS disalin ke tmpfs, sehingga media boot bisa **dicabut** | parameter `copy2ram` / `toram` |
| **Kompresi + varian paket** | SquashFS **zstd** (default), varian `minimum`/`standard`/`toolbox`/`ultra` | `minios-cmd -c zstd -pv standard` |

Ditambah dua hal yang membuatnya terasa normal di mesin kecil: initramfs **dracut**
(default di builder mereka), dan sistem berkas read-only sehingga I/O tulis hampir nol
(tidak ada fragmentasi, tidak ada disk thrash).

**Kenapa "RAM kecil" bisa?** Bukan karena sistemnya ajaib, tapi karena tiga hal
dikalikan:

1. **Ukuran sistem ditekan** — varian `minimum` hanya memuat DE + utilitas dasar.
   SquashFS zstd memampatkan ~2,5–3×: rootfs 900 MB–1 GB di media ≈ 2,5–3 GB setelah
   diekstrak, dan yang harus muat di RAM hanya bagian yang terdekompresi saat dipakai —
   kalau memakai `copy2ram`, seluruh image SquashFS (bukan hasil ekstraknya) yang disalin.
2. **Tidak ada tulis ke disk** — semua perubahan ke overlay di RAM.
3. **Swap terkompresi (zram)** — menambah kapasitas efektif tanpa menyentuh disk.

Itulah sebabnya angka pemasaran "jalan di RAM 256 MB–1 GB" masuk akal untuk varian
minimum tanpa aplikasi berat.

---

## 2. Padanan di Fedora (yang dipakai RAPort OS)

Fedora sudah punya seluruh bahan; tidak perlu mengubah kernel.

| Kebutuhan MiniOS | Padanan Fedora/dracut | Catatan |
|---|---|---|
| `copy2ram` / `toram` | **`rd.live.ram=1`** (dmsquash-live menyalin rootfs SquashFS ke tmpfs) | media boleh dicabut setelah boot |
| overlay sesi | **`rd.live.overlay.overlayfs=1`** (butuh `dmsquash-live-autooverlay`) | tidak perlu dm-snapshot |
| persistensi opsional | **`rd.live.overlay=LABEL=RAPORTCHANGES`** | file `changes.dat` di USB, mirip `changes=` |
| SquashFS zstd | `mksquashfs -comp zstd -b 1M` | sama seperti default MiniOS |
| swap terkompresi | **`zram-generator`**: `zram-size = ram / 2`, `compression-algorithm = zstd` | aktif lewat systemd unit |
| sysctl hemat RAM | `vm.swappiness=180`, `vm.page-cluster=0` | cocok untuk zram |
| initramfs | `dracut` + modul `dmsquash-live` | Fedora asli |

Berkas konfigurasi yang kita kirim ada di **`iso/ram/`**:

```
iso/ram/zram-generator.conf     # /etc/systemd/zram-generator.conf
iso/ram/dracut-live.conf        # /etc/dracut.conf.d/50-raport-live.conf
iso/ram/99-raport-ram.conf      # /etc/sysctl.d/99-raport-ram.conf
iso/ram/raport-ram-info.sh      # /usr/local/bin/raport-ram-info (cek status RAM boot)
```

### Perintah boot

Di menu GRUB edisi **Nano**:

```
linux /images/pxeboot/vmlinuz ... rd.live.ram=1 rd.live.overlay.overlayfs=1 rd.live.check=0 quiet rhgb
```

Edisi **Air** (hybrid, hemat RAM): tanpa `rd.live.ram`, cukup overlayfs + zram — rootfs
dibaca dari media, sesi tetap di RAM.

Edisi **Pro**: instal ke disk seperti biasa (Anaconda, btrfs + snapper), `zswap.enabled=1`.

### Hitung-hitungan RAM (agar tidak overclaim)

| Skenario | Isi RAM setelah boot | RAM minimum realistis |
|---|---|---|
| Nano, `rd.live.ram=1`, tanpa aplikasi tambahan | image SquashFS ~1,1 GB di tmpfs + ~600 MB sistem berjalan | **2 GB** (3 GB nyaman) |
| Nano, mode `copy2ram` penuh + zram aktif | ~1,1 GB image + swap terkompresi | 2 GB (dengan zram `ram/2`) |
| Air (rootfs dari media, sesi di RAM) | ±700 MB | **4 GB** |
| Pro (terinstal) | ±1,2–1,8 GB idle | **8 GB** |

Angka `iso.estimated_mb` di `iso/versions.json` dipakai sebagai batas atas ukuran ISO.

### Verifikasi setelah boot

```bash
raport-ram-info          # menampilkan /proc/cmdline, tmpfs, zram, overlay
zramctl                  # swap terkompresi aktif?
mount | grep -E 'overlay|tmpfs on /'
free -h
```
`raport-ram-info` disertakan di semua edisi live RAPort OS.

---

## 3. Kenapa tetap Fedora, bukan Debian

| Aspek | MiniOS (Debian/Ubuntu/Devuan) | RAPort OS (Fedora) |
|---|---|---|
| Pemaket | `debootstrap` + `apt` | kickstart + `dnf` (`livemedia-creator`/`kiwi`) |
| Initramfs | dracut (default) / livekit | dracut murni |
| Driver | bebas non-free lewat repo | RPM Fusion (NVIDIA, codec) |
| Keamanan | AppArmor di beberapa turunan | SELinux enforcing (default kickstart kita) |
| Shell | XFCE/LXQt/Flux/Cinnamon | **XFCE 4.20 + tema RAPort-Win11** |

Konsekuensinya: MiniOS memakai **aufs** pada beberapa build lama (kernel patch), sedangkan
Fedora memakai **overlayfs** di kernel utama. Karena itu RAPort OS **tidak** membawa
`aufs` sama sekali — semua overlay memakai `overlayfs` bawaan, sehingga tidak perlu kernel
khusus dan tetap bisa menerima update kernel Fedora.

---

## 4. Batas jujur

* Boot dari RAM **membatasi ukuran aplikasi**: menyalin image 3,4 GB (edisi Pro) ke RAM
  butuh 8 GB+ hanya untuk image — karena itu hanya **Nano** yang default RAM-boot.
* `rd.live.ram` tetap memuat SquashFS **terkompresi** ke tmpfs; bukan berarti seluruh
  sistem terdekompresi tinggal di RAM.
* Live-cd tidak menyimpan perubahan kecuali `changes.dat` disiapkan (atau instal ke disk).
* ISO **belum dibangun** di CI: runner GitHub standar tidak punya `/dev/kvm` dan tidak
  `--privileged`. Yang diverifikasi otomatis adalah **rendering kickstart, matriks edisi,
  dan seluruh konfigurasi RAM** (`tools/build-iso.py --validate`, artefak `reference/`).
  Perintah build lengkap ada di `docs/ISO-BUILD.md`.

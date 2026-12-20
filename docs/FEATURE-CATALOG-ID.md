# Katalog fitur referensi — Winux 11.25.12 LTS (Pro) & Zorin OS 18.1 Pro

Dokumen ini mendaftar **setiap fitur yang dipasarkan** oleh kedua distro referensi —
termasuk yang hanya ada di edisi **berbayar** — lalu menjelaskan **apa isinya**, **bagaimana
RAPort OS menyediakannya**, **status**, dan **bukti yang bisa dicek**.

Cara membaca kolom **Status**:

| Simbol | Arti |
|---|---|
| ✅ | diimplementasikan **native** di RAPort OS (shell/tema/PowerTools/CLI milik sendiri) |
| 🔵 | perangkat lunak bebas yang dipasang **satu klik** dari Fedora / RPM Fusion / Flathub |
| 🟡 | ada padanannya, tetapi mesinnya berbeda (dan itu dijelaskan) |
| ⛔ | tidak dapat dipindahkan ke XFCE, atau memang bukan perangkat lunak (jasa/pemasaran) |

> **Catatan sumber & lisensi.** Daftar fitur diambil dari **dokumentasi publik** kedua
> distro (situs resmi, changelog, ulasan pers). ISO berbayar **tidak** diunduh, diekstrak,
> atau disebar ulang — termasuk mirror pihak ketiga. Yang "diekstrak" di sini adalah
> **spesifikasi perilakunya**, lalu dibangun ulang dengan kode dan aset sendiri. Aplikasi
> pihak ketiga dipasang dari repo resminya masing-masing (semuanya perangkat lunak bebas),
> sehingga hasil fungsionalnya sama tanpa melanggar lisensi.

---

## A. Winux 11.25.12 LTS — seluruh fitur (Free + Pro $35)

Total: **38 fitur** (Pro ditandai di kolom edisi).

| # | Fitur (edisi) | Apa itu | Implementasi di RAPort OS | Status | Bukti / perintah |
|---|---|---|---|---|---|
| W01 | Basis Ubuntu 24.04 LTS | distro induk Debian-based | Basis **Fedora** (RPM) — target yang Anda minta; semua padanan memakai paket Fedora | 🟡 | `docs/ISO-BUILD.md`, `installer/install-ci-deps.sh` |
| W02 | Desktop KDE Plasma 5 | shell KDE | Shell **XFCE 4.20** yang dibentuk ulang jadi Windows 11 | 🟡 | `screenshots/01-desktop.png` |
| W03 | Tema Windows 10/11 | tema KDE | Tema asli `RAPort-Win11` + `-Dark` (GTK3 + xfwm4), dibuat `tools/gen-assets.py` | ✅ | `theme/RAPort-Win11*`, screenshot 03–06 |
| W04 | Skin PowerTools RedSand W10/W11 (Pro) | tampilan aplikasi setting | PowerTools 8 halaman dengan dark/light + 6 warna aksen + CSS sendiri | ✅ | `apps/powertools/raport-powertools.py` |
| W05 | Kernel 6.14 | kernel baru untuk hardware baru | Kernel Fedora (rilis bergulir), bukan bagian yang dikirim repo | 🟡 | `uname -r` di banner terminal |
| W06 | Repo driver NVIDIA | driver proprietary siap pakai | `sudo raport-full --nvidia` (RPM Fusion + `akmod-nvidia`) | 🔵 | `installer/raport-full.sh --nvidia` |
| W07 | Mesa terbaru (Kisak PPA) | driver grafis mutakhir | `mesa-*` + `rpmfusion-nonfree` (jalur Fedora) | 🟡 | profil `pro` |
| W08 | Dukungan BIOS legacy + EFI | boot di mesin lama/baru | Dijelaskan di `docs/ISO-BUILD.md` (kickstart + GRUB EFI/legacy) | 🟡 | `iso/raport-os.ks` |
| W09 | Dukungan Android + Play Store + OpenGL | aplikasi Android | `waydroid` (butuh modul kernel) | 🔵 | `raport-full --profile creative`, fitur `android` |
| W10 | GUI OneDrive | sinkronisasi OneDrive | `rclone` + template PowerTools + mount FUSE | 🔵 | fitur `onedrive` |
| W11 | Live wallpaper native | wallpaper bergerak | resep `xwinwrap` + `mpv` di dokumen (tidak default karena Xvfb/WM tanpa komposit) | 🟡 | `docs/FEATURE-MATRIX.md` baris 4/⛔… |
| W12 | Microsoft Edge | browser bawaan | Firefox sebagai browser bawaan (Edge/Chromium tidak dikirim) | 🟡 | fitur `browsers` |
| W13 | Thunderbird | klien email | `thunderbird` | 🔵 | `sudo dnf install thunderbird` |
| W14 | HardInfo (info sistem) | panel hardware | `raport-fetch` (banner 9 baris) + PowerTools → Device & Performance | ✅ | `screenshots/08-terminal.png` |
| W15 | ONLYOFFICE | office kompatibel MS | LibreOffice di ISO + **ONLYOFFICE dari Flathub** | 🔵 | fitur `onlyoffice` |
| W16 | Login screen Active Directory | login domain korporat | `realmd`/`sssd`/`adcli` + `lightdm-gtk-greeter` | 🔵 | fitur `activedirectory`, `identity` |
| W17 | MissionCenter | monitor sistem modern | Flatpak `io.missioncenter.MissionCenter` + `xfce4-taskmanager` bertema | 🔵 | fitur `monitoring`, screenshot 09 |
| W18 | **PowerTools Free + Pro key ($35)** | Control Panel/Settings ala Windows, Pro membuka panel tambahan | **PowerTools gratis penuh**: System, Personalization, Layouts, Device, Apps, Gaming, Enterprise, About + katalog 33 fitur | ✅ | screenshot 03–06, 14 |
| W19 | Wine stable | menjalankan `.exe`/`.msi` | `wine` + `winetricks` + aksi Thunar "Run with Wine" | ✅ | fitur `wine` |
| W20 | Microsoft Teams | klien rapat | Flatpak `com.github.IsmaelMartinez.teams_for_linux` | 🔵 | `flatpak install flathub com.github.IsmaelMartinez.teams_for_linux` |
| W21 | Koleksi wallpaper Win11 | aset Microsoft | **4 wallpaper orisinal** "bloom" (teal/biru/merah) + **dune** (pasir hangat) dirender prosedural | ✅ | `assets/wallpapers/*.png`, screenshot 04 |
| W22 | Google Chrome | browser kedua | **tidak dikirim**: hanya Firefox (paket `firefox`); Chromium sengaja dihapus | 🟡 | `features.json` → `browsers` = [`firefox`] |
| W23 | 4K Video Downloader | unduh video | `yt-dlp` (+ GUI QDMagnet/Qt) | 🔵 | fitur `downloader` |
| W24 | Oracle Java | runtime Java | `java-21-openjdk` / `java-latest-openjdk` | 🔵 | `sudo dnf install java-21-openjdk` |
| W25 | Heroic Games Launcher | Epic/GOG/Amazon | Flatpak `com.heroicgameslauncher.hgl` | 🔵 | fitur `heroic` |
| W26 | MangoHud + Feral GameMode | overlay FPS + optimasi | `mangohud`, `gamemode`, `goverlay` (RPM Fusion) | 🔵 | fitur `mangohud` |
| W27 | Steam terpasang | toko game | `steam` (RPM Fusion) | 🔵 | fitur `steam` |
| W28 | WinBoat + Docker (aplikasi Windows) | container Windows penuh | `wine`+`winetricks` (ringan) atau **Bottles** (sandbox, Flathub) | 🟡 | fitur `wine`, `bottles` |
| W29 | Start menu/taskbar/ikon/right-click ala Windows | shell theming | Whisker Menu + panel 46 px + tema ikon + menu Thunar kustom | ✅ | screenshot 01, 02, 07 |
| W30 | Wallpaper & tema stok Win11 | aset Microsoft | diganti artwork orisinal (tidak menyalin aset Microsoft) | 🟡 | `tools/gen-assets.py` |
| W31 | Konsole/Dolphin bergaya Terminal/Explorer | theming aplikasi | `xfce4-terminal` dengan profil RAPort + Thunar gaya Explorer | ✅ | screenshot 07, 08 |
| W32 | Shortcut Office web-app | tautan PWA | launcher `raport-*.desktop` + katalog PowerTools | 🔵 | `assets/apps/` |
| W33 | Kebutuhan rendah (2 GB RAM, dual-core) | optimasi ringan | XFCE 4.20 memang lebih ringan dari KDE; PowerTools/daemon minim | ✅ | `docs/ARCHITECTURE.md` |
| W34 | Firewall ufw | firewall | `firewalld` + `firewall-config` (padanan Fedora) | 🔵 | fitur `firewall` |
| W35 | Dukungan ZFS | filesystem ZFS | `zfs-fuse` + `snapper`/`btrfs` untuk snapshot | 🔵 | fitur `zfs` |
| W36 | Python + Git preinstalled | tooling developer | `python3`, `git` (dasar Fedora) + `code` opsional | ✅ | `installer/install-ci-deps.sh` |
| W37 | Satu tombol pindah Win10 ↔ Win11 / light–dark | tema global | PowerTools → Personalization (Dark/Light) + `raport-layout win11/win10` | ✅ | screenshot 13, 15 |
| W38 | Lisensi GPLv3 | lisensi kode | RAPort OS juga **GPLv3** (`LICENSE`) | ✅ | `LICENSE` |

**Ringkasan Winux:** 12 ✅ · 16 🔵 · 10 🟡 · 0 ⛔ — dari 38 fitur.

---

## B. Zorin OS 18.1 Pro — seluruh fitur (Core + Pro $49)

Total: **30 fitur** (Pro ditandai di kolom edisi).

| # | Fitur (edisi) | Apa itu | Implementasi di RAPort OS | Status | Bukti / perintah |
|---|---|---|---|---|---|
| Z01 | Basis GNOME 46 / Ubuntu 24.04 (Core/Pro) | desktop GNOME dimodifikasi | XFCE 4.20 + shell sendiri | 🟡 | `docs/FEATURE-MATRIX-ZORIN.md` |
| Z02 | Zorin Appearance (satu aplikasi untuk semua tampilan) | layout, tema, aksen, font, panel | **PowerTools** 8 halaman + `raport-layout` CLI | ✅ | screenshot 04, 14 |
| Z03 | **Windows-like layout** (Core) | taskbar bawah + start kiri | preset `win10` | ✅ | `screenshots/15-layout-win10.png` |
| Z04 | **Touch layout** (Core) | target sentuh besar | preset `touch` (panel 62 px, ikon 44 px) | ✅ | `raport-layout touch` |
| Z05 | **Windows List-like layout** (Core) | judul jendela di taskbar | preset `winlist` (`show-labels=true`) | ✅ | `raport-layout winlist` |
| Z06 | **GNOME Shell-like layout** (Core) | top bar + overview | preset `gnome` (panel atas `p=11`) | ✅ | `raport-layout gnome` |
| Z07 | **Windows 11-like layout** (Pro) | taskbar tengah mengambang | preset `win11` — **default RAPort OS** | ✅ | `screenshots/01-desktop.png` |
| Z08 | **macOS-like layout** (Pro) | top bar + dock bawah, tombol kiri | preset `macos` (panel-2 dock; tema `…-LeftBtn` untuk tombol kiri) | ✅ | `screenshots/16-layout-macos.png` |
| Z09 | **Windows Classic layout** (Pro) | taskbar klasik + label | preset `winclassic` | ✅ | `raport-layout winclassic` |
| Z10 | **ChromeOS-like layout** (Pro) | shelf mengambang | preset `chromeos` (56 % lebar, 48 px) | ✅ | `raport-layout chromeos` |
| Z11 | **Compact panel layout** (Pro) | panel kecil, hemat ruang | preset `compact` (32 %, 30 px, autohide) | ✅ | `raport-layout compact` |
| Z12 | **Ubuntu-like layout** (Pro) | top bar + dock kiri | preset `ubuntu` (dock vertikal `p=5`) | ✅ | `screenshots/17-layout-ubuntu.png` |
| Z13 | **elementary OS-like layout** (Pro) | top bar + dock tengah | preset `elementary` | ✅ | `raport-layout elementary` |
| Z14 | **Cinnamon-like layout** (Pro) | panel gelap penuh | preset `cinnamon` (42 px + `background-rgba` gelap) | ✅ | `raport-layout cinnamon` |
| Z15 | Panel mengambang + sudut membulat (18.0) | desain panel baru | panel `p=12` (tengah, mengambang) + sudut membulat di tema xfwm4 | ✅ | screenshot 01 |
| Z16 | Zorin Connect (phone link) | notifikasi, file, clipboard, remote | **KDE Connect** (proyek bebas yang sama keluarganya) | 🔵 | fitur `phone-connect` |
| Z17 | Windows App Support + database 240+ installer | deteksi `.exe` dan alternatifnya | `wine` + aksi Thunar + katalog PowerTools (33 entri) | ✅ | fitur `wine`, `features.json` |
| Z18 | Suite kreatif: video editor (Pro) | editing video multi-track | `kdenlive` | 🔵 | fitur `videoedit` |
| Z19 | Suite kreatif: image editor (Pro) | editor foto/PSD | `gimp` | 🔵 | fitur `photoedit` |
| Z20 | Suite kreatif: ilustrasi (Pro) | vektor | `inkscape` | 🔵 | fitur `vector` |
| Z21 | Suite kreatif: DAW (Pro) | audio workstation | `ardour8` | 🔵 | fitur `audio` |
| Z22 | Suite kreatif: animasi & 3D (Pro) | 3D + animasi | `blender` | 🔵 | fitur `3d` |
| Z23 | Produktivitas: manajer tugas (Pro) | to-do + sinkron | `planify` | 🔵 | fitur `tasks` |
| Z24 | Produktivitas: catatan tulisan tangan (Pro) | anotasi PDF/pen | `xournalpp` | 🔵 | fitur `notes` |
| Z25 | Produktivitas: Deskflow (Pro) | satu keyboard/mouse lintas komputer | `deskflow` | 🔵 | fitur `deskflow` |
| Z26 | Produktivitas: Network Displays (Pro) | layar nirkabel | `gnome-network-displays` | 🔵 | fitur `netdisplay` |
| Z27 | Wallpaper abstrak eksklusif (Pro) | aset seni | 4 wallpaper orisinal (3 bloom + 1 dune) | 🟡 | `assets/wallpapers/` |
| Z28 | Toko aplikasi (Ubuntu/Flatpak/Snap) | software center | Flatpak + Flathub + `dnf`/`dnfdragora` (padanan) | 🟡 | `installer/raport-full.sh` |
| Z29 | Snap Assist / Tiling Shell (6 tata letak) | tiling bergaya Windows | snap `Super+←/→/↑` di xfwm4 + helper | ✅ | `screenshots/11-window-snapping.png` |
| Z30 | Jelly animation · Desktop Cube · instalasi satu klik · dukungan instalasi | efek & jasa | ⛔ tidak portabel ke WM tanpa komposit / berupa jasa berbayar | ⛔ | `docs/FEATURE-MATRIX-ZORIN.md` |

**Ringkasan Zorin:** 16 ✅ · 10 🔵 · 3 🟡 · 1 ⛔ — dari 30 fitur.
*(Z02–Z15 = Zorin Appearance + 12 layout: seluruh 8 layout Pro tersedia gratis di sini.)*

---

## C. Cara mengaktifkan semuanya

```bash
sudo raport-full                  # profil full: shell + 33 paket fitur (66 paket dnf + 4 Flatpak)
sudo raport-full --list           # lihat katalog & tier tanpa mengubah apa pun
raport-layout --list              # 12 layout + yang sedang aktif
raport-powertools --page layouts  # GUI pemilih layout
```

Detail tiap paket, troubleshooting, dan tabel profil: **`docs/FULL-INSTALL.md`**.

---

## D. Yang secara sadar **tidak** diambil

| Aset | Alasan |
|---|---|
| ISO Winux Pro / Zorin OS Pro (termasuk mirror `hclcdev12/Zorin-OS-Pro`) | produk berbayar; mirror tidak memberi lisensi, dan menyebarkannya melanggar hak cipta |
| Wallpaper, ikon, tema, installer milik kedua vendor | karya berhak cipta — diganti aset orisinal |
| Layanan support berbayar | jasa, bukan perangkat lunak — diganti laporan verifikasi CI |
| Merek "Winux"/"Zorin" pada produk | risiko sengketa merek (Winux pernah berselisih dengan Microsoft) |

Yang diambil hanya **perilaku dan konfigurasi** (posisi panel, dock, menu, ukuran ikon,
sisi tombol, skema warna) — itu bukan objek hak cipta — plus perangkat lunak bebas dari
repo resminya.

---

## E. Peta katalog internal (33 fitur) → baris di atas

`apps/powertools/features.json` adalah sumber kebenaran yang dipakai PowerTools dan
`raport-full`. Setiap id di bawah ini terhubung ke baris fitur referensi di bagian A/B:

| id katalog | Nama di PowerTools | Baris referensi |
|---|---|---|
| `shell` | RAPort Win11 Shell (taskbar, Start, decorations) | W02 W03 W29 |
| `wine` | Windows app compatibility (Wine + Winetricks) | W19 W28 |
| `flatpak` | Flatpak + Flathub | W15 W17 W25 W28 (Flathub sebagai kanal) |
| `onlyoffice` | ONLYOFFICE / LibreOffice productivity | W15 |
| `browsers` | Edge / Chrome / Firefox browsers | W12 W22 |
| `archive` | 7-Zip / RAR / ZIP archive support | W23 (7-Zip) + `p7zip/unrar` |
| `onedrive` | OneDrive sync (GUI wrapper) | W10 |
| `steam` | Steam | W27 |
| `heroic` | Heroic Games Launcher | W25 |
| `mangohud` | MangoHud + Feral GameMode | W26 |
| `codecs` | Full multimedia codecs | W07 W11 |
| `obs` | OBS Studio / creator stack | W18 (kreatif) |
| `activedirectory` | Active Directory / domain join | W16 |
| `firewall` | Firewall (firewalld + GUI) | W34 |
| `backup` | System snapshots & backups | W35 |
| `zfs` | ZFS / Btrfs storage tooling | W35 |
| `remoteaccess` | Remote desktop & VPN | W16 W33 |
| `identity` | Hardware security & SSO | W16 |
| `monitoring` | Fleet monitoring agent | W17 |
| `layouts` | 12 desktop layouts (Windows 11 / macOS / Ubuntu / ChromeOS ...) | Z02–Z15 |
| `phone-connect` | Phone link (KDE Connect / Zorin Connect class) | Z16 |
| `videoedit` | Kdenlive video editor | Z18 |
| `photoedit` | GIMP image editor | Z19 |
| `vector` | Inkscape vector studio | Z20 |
| `3d` | Blender 3D & animation | Z22 |
| `audio` | Ardour digital audio workstation | Z21 |
| `tasks` | Planify task manager | Z23 |
| `notes` | Xournal++ handwritten notes | Z24 |
| `deskflow` | Deskflow keyboard/mouse sharing | Z25 |
| `netdisplay` | Wireless display receiver | Z26 |
| `bottles` | Bottles (Windows app sandboxes) | W28 |
| `android` | Android apps (Waydroid) | W09 |
| `downloader` | 4K video downloader (yt-dlp) | W23 |

# Reference extraction report

## MiniOS (linux-live build system)

- extraction: `offline`
- licence: GPL-2.0
- framework: linux-live (livekit) — layered SquashFS modules + dracut initramfs
- package variants: minimum, standard, toolbox, ultra
- desktop environments: core, flux, xfce, lxqt
- compression: xz, lzo, gz, lz4, zstd (default zstd)
- initramfs builders: livekit, dracut (default dracut)
- RAM boot: layered SquashFS modules mounted read-only, session changes in an overlay (aufs/overlayfs) on tmpfs; the whole image can be copied to RAM so the boot medium may be removed
- live parameters: copy2ram, toram, changes=, from=, extramod=, noload=
- Fedora equivalent: rd.live.ram=1, rd.live.overlay.overlayfs=1, copytoram, rd.live.overlay=LABEL=RAPORTCHANGES

## Editions rendered from this data

- RAPort OS Nano (`nano`) — RAM ≥ 2 GB · boot `ram` · 6 features
- RAPort OS Air (`air`) — RAM ≥ 4 GB · boot `hybrid` · 13 features
- RAPort OS Pro (`pro`) — RAM ≥ 8 GB · boot `disk` · 33 features

## Winux / Zorin published features

- Winux: 38 entries {'native': 12, 'oneclick': 16, 'equiv': 10, 'na': 0}
- Zorin: 30 entries {'native': 16, 'oneclick': 10, 'equiv': 3, 'na': 1}
- Paid images were not downloaded; only published feature lists are used.

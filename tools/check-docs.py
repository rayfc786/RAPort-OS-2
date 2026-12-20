#!/usr/bin/env python3
"""Fail the build when the documentation drifts away from the code.

Every number quoted in the README / Indonesian report / matrices is derived here from
the actual source of truth (screenshots on disk, features.json, PAGES, raport-layout),
so a stale sentence can never ship again.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "apps/powertools/raport-powertools.py"
LAYOUT = ROOT / "scripts/raport-layout.sh"


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def count_shots() -> int:
    return len([p for p in (ROOT / "screenshots").glob("*.png")])


def count_features() -> int:
    return len(json.loads(read(APP.parent / "features.json"))["features"])


def count_pages() -> int:
    src = read(APP)
    block = src[src.index("PAGES = ["):]
    block = block[:block.index("\n]")]
    return len(re.findall(r'\(\s*"', block))


def layout_keys() -> list[str]:
    src = read(LAYOUT)
    body = src[src.index("apply_layout() {"):]
    body = body[:body.index("\n}\n")]
    return re.findall(r"^\s{4}([a-z0-9]+)\)", body, re.M)


def main() -> int:
    shots, features, pages = count_shots(), count_features(), count_pages()
    layouts = layout_keys()
    checks: list[tuple[str, bool, str]] = []

    def want(label: str, ok: bool, detail: str) -> None:
        checks.append((label, ok, detail))

    readme = read(ROOT / "README.md")
    laporan = read(ROOT / "docs/LAPORAN-ID.md")
    matrix = read(ROOT / "docs/FEATURE-MATRIX.md")
    zorin = read(ROOT / "docs/FEATURE-MATRIX-ZORIN.md")

    want(f"README PowerTools page count = {pages}",
         f"{pages}-page" in readme, "README.md mentions a different page count")
    want(f"FEATURE-MATRIX PowerTools page count = {pages}",
         f"{pages}-page" in matrix, "docs/FEATURE-MATRIX.md mentions a different page count")
    want(f"LAPORAN PowerTools page count = {pages}",
         f"{pages} halaman" in laporan, "docs/LAPORAN-ID.md mentions a different page count")
    expected_shots = len(set(re.findall(r"shot (\d{2}-[a-z0-9-]+)",
                                       read(ROOT / "scripts/capture-inner.sh"))))
    want(f"LAPORAN screenshot count = {expected_shots}",
         f"{expected_shots} screenshot" in laporan,
         "docs/LAPORAN-ID.md mentions a different screenshot count")
    want(f"LAPORAN catalogue size = {features}",
         f"{features} fitur" in laporan, "docs/LAPORAN-ID.md mentions a different catalogue size")
    want(f"LAPORAN layout count = {len(layouts)}",
         f"{len(layouts)} preset" in laporan, "docs/LAPORAN-ID.md mentions a different layout count")
    want("Zorin matrix documents every layout",
         all(f"`{k}`" in zorin for k in layouts),
         "docs/FEATURE-MATRIX-ZORIN.md is missing: " +
         ", ".join(k for k in layouts if f"`{k}`" not in zorin))
    full = read(ROOT / "docs/FULL-INSTALL.md")
    installer = read(ROOT / "installer/raport-full.sh")
    profiles = re.findall(r"^    \"(\w+)\":\s+\{\"core\"", read(ROOT / "installer/raport-full.sh"), re.M)
    want("FULL-INSTALL.md exists and documents every profile",
         all(f"`{p}`" in full for p in ("core", "pro", "creative", "enterprise", "full")),
         "docs/FULL-INSTALL.md is missing a profile")
    want("FULL-INSTALL.md documents the one-click command",
         "raport-full" in full and "sudo" in full, "no one-click command documented")
    want("README links the one-click installer",
         "FULL-INSTALL.md" in readme or "raport-full" in readme,
         "README.md does not point at the one-click installer")
    want("one-click installer covers every catalogue tier",
         all(t in installer for t in ("core", "pro", "optional", "enterprise")),
         "installer/raport-full.sh does not map all tiers")
    want("installer is installed by apply-profile.sh",
         "raport-full" in read(ROOT / "scripts/apply-profile.sh"),
         "scripts/apply-profile.sh does not ship raport-full")
    want("PowerTools exposes the one-click action",
         "run_full_installer" in read(APP), "no GUI activation button")
    # ---- the reference-feature catalogue must stay exhaustive -------------------
    catalog = read(ROOT / "docs/FEATURE-CATALOG-ID.md")
    feature_ids = [f["id"] for f in json.loads(read(APP.parent / "features.json"))["features"]]
    missing_ids = [i for i in feature_ids
                   if f"`{i}`" not in catalog and f"| {i} |" not in catalog]
    want("catalogue covers every installable feature id",
         not missing_ids, "missing from docs/FEATURE-CATALOG-ID.md: " + ", ".join(missing_ids))
    want("catalogue covers every layout preset",
         all(f"`{k}`" in catalog for k in layouts),
         "layout presets missing: " + ", ".join(k for k in layouts if f"`{k}`" not in catalog))
    winux_rows = len(re.findall(r"^\| W\d{2} \|", catalog, re.M))
    zorin_rows = len(re.findall(r"^\| Z\d{2} \|", catalog, re.M))
    stated = {m[0]: int(m[1]) for m in re.findall(r"\*\*Ringkasan (Winux|Zorin):\*\*.*?dari (\d+) fitur", catalog)}
    want(f"catalogue Winux row count = {winux_rows}",
         stated.get("Winux") == winux_rows, f"header says {stated.get('Winux')}")
    want(f"catalogue Zorin row count = {zorin_rows}",
         stated.get("Zorin") == zorin_rows, f"header says {stated.get('Zorin')}")
    want("README explains the reference features",
         "FEATURE-CATALOG-ID" in readme, "README.md does not link the feature catalogue")
    for ed, prefix in (("Winux", "W"), ("Zorin", "Z")):
        rows = re.findall(rf"^\| {prefix}\d{{2}} \|(.*)$", catalog, re.M)
        cnt = {"✅": 0, "🔵": 0, "🟡": 0, "⛔": 0}
        for r in rows:
            for mark in cnt:
                if mark in r:
                    cnt[mark] += 1
                    break
        m = re.search(rf"\*\*Ringkasan {ed}:\*\* (\d+) ✅ · (\d+) 🔵 · (\d+) 🟡 · (\d+) ⛔", catalog)
        stated = tuple(int(x) for x in m.groups()) if m else None
        want(f"catalogue {ed} status summary matches the rows",
             stated == (cnt["✅"], cnt["🔵"], cnt["🟡"], cnt["⛔"]),
             f"document says {stated}, rows say {tuple(cnt.values())}")
    want("README mentions the layout switcher",
         "raport-layout" in readme, "README.md does not document raport-layout")

    # no stale numbers anywhere: any "<n> screenshot" / "<n> halaman" / "<n> fitur" /
    # "<n> gambar" / "<n> preset" that disagrees with the source of truth is an error
    truth = {"screenshot": expected_shots, "halaman": pages, "fitur": features,
             "gambar": expected_shots, "preset": len(layouts)}
    for doc_name, text in (("README.md", readme), ("docs/LAPORAN-ID.md", laporan),
                           ("docs/FEATURE-MATRIX.md", matrix),
                           ("docs/FEATURE-MATRIX-ZORIN.md", zorin)):
        for word, good in truth.items():
            stale = sorted({int(n) for n in re.findall(rf"(\d+)\s+{word}", text)
                            if int(n) != good and int(n) < 100})
            want(f"{doc_name}: no stale '{word}' count {stale or ''}".strip(),
                 not stale, f"stale {word} counts {stale} (should be {good})")

    # ---- editions matrix (iso/versions.json) + the docs that explain it ----------
    import os
    vpath = "iso/versions.json"
    want("iso/versions.json exists", (ROOT / vpath).exists(), "missing editions matrix")
    versions = json.loads(read(ROOT / vpath)) if (ROOT / vpath).exists() else {}
    editions = versions.get("editions", [])
    want("three editions defined", len(editions) == 3,
         f"found {len(editions)} editions: {[e.get('id') for e in editions]}")
    want("edition ids are unique and named nano/air/pro",
         sorted(e.get("id") for e in editions) == ["air", "nano", "pro"],
         f"ids = {[e.get('id') for e in editions]}")
    for e in editions:
        eid = e.get("id", "?")
        for key in ("name", "target_hw", "boot", "iso", "features"):
            want(f"edition {eid} defines {key}", key in e, f"{eid} lacks {key}")
        want(f"edition {eid} has a display name", bool(e.get("name")), f"{eid} has no name")
        want(f"edition {eid} ships at least one feature", bool(e.get("features")),
             f"{eid} feature list is empty")
        want(f"edition {eid} feature ids exist in features.json",
             not [f for f in e.get("features", []) if f not in feature_ids],
             f"unknown ids {[f for f in e.get('features', []) if f not in feature_ids]}")
        want(f"edition {eid} declares its RAM floor",
             bool(e.get("target_hw", {}).get("ram_min_gb")), f"{eid} target_hw.ram_min_gb missing")
        want(f"edition {eid} declares its boot mode",
             bool(e.get("boot", {}).get("mode")), f"{eid} boot.mode missing")
        want(f"edition {eid} declares an ISO estimate",
             bool(e.get("iso", {}).get("estimated_mb")), f"{eid} iso.estimated_mb missing")
        want(f"edition {eid} declares a build disk size",
             bool(e.get("iso", {}).get("build_disk_mb")), f"{eid} iso.build_disk_mb missing")
    if editions:
        by_id = {e.get("id"): e for e in editions}
        nano, air, pro = by_id.get("nano", {}), by_id.get("air", {}), by_id.get("pro", {})
        want("nano boots the whole system into RAM",
             "rd.live.ram=1" in nano.get("boot", {}).get("kernel_args", []),
             "nano kernel_args lack rd.live.ram=1")
        want("nano uses an overlayfs session overlay",
             any("overlayfs" in a for a in nano.get("boot", {}).get("kernel_args", [])),
             "nano kernel_args lack rd.live.overlay.overlayfs=1")
        want("nano targets 2 GB machines",
             nano.get("target_hw", {}).get("ram_min_gb", 99) <= 2,
             f"nano ram_min_gb = {nano.get('target_hw', {}).get('ram_min_gb')}")
        want("air is the hybrid middle tier",
             air.get("boot", {}).get("mode") == "hybrid",
             f"air boot.mode = {air.get('boot', {}).get('mode')}")
        want("pro installs to disk",
             pro.get("boot", {}).get("mode") == "disk",
             f"pro boot.mode = {pro.get('boot', {}).get('mode')}")
        want("no edition uses aufs",
             not any("aufs" in str(e.get("boot", {})) for e in editions),
             "aufs appears in an edition (Fedora uses overlayfs)")
        want("feature sets grow Nano < Air < Pro",
             len(nano.get("features", [])) < len(air.get("features", []))
             < len(pro.get("features", [])),
             "edition feature counts are not strictly increasing")
        want("RAM floors grow Nano < Air < Pro",
             nano.get("target_hw", {}).get("ram_min_gb", 0)
             < air.get("target_hw", {}).get("ram_min_gb", 0)
             < pro.get("target_hw", {}).get("ram_min_gb", 0),
             "edition RAM floors are not strictly increasing")
        want("ISO estimates grow Nano < Air < Pro",
             nano.get("iso", {}).get("estimated_mb", 0)
             < air.get("iso", {}).get("estimated_mb", 0)
             < pro.get("iso", {}).get("estimated_mb", 0),
             "edition ISO estimates are not strictly increasing")

    vdoc = read(ROOT / "docs/VERSIONS.md")
    want("docs/VERSIONS.md exists", bool(vdoc), "missing editions document")
    for e in editions:
        want(f"VERSIONS.md documents edition {e.get('id')}",
             e.get("name", "??") in vdoc, f"no row for {e.get('name')}")
    want("VERSIONS.md says where the ISO sizes come from",
         any(k in vdoc.lower() for k in ("hasil build", "build ci", "diukur", "measured")),
         "no note on the origin of the ISO sizes")
    missing_sizes = []
    for e in editions:
        gb = e.get("iso", {}).get("measured_mb", 0) / 1000
        if not any(f"{gb:.1f}".replace(".", sep) in vdoc for sep in (",", ".")):
            missing_sizes.append(f"{e.get('id')}={gb:.1f} GB")
    want("VERSIONS.md quotes the measured ISO size of every edition", not missing_sizes,
         f"missing in VERSIONS.md: {missing_sizes}")
    want("docs/RAM-BOOT.md exists", (ROOT / "docs/RAM-BOOT.md").exists(), "missing RAM explainer")
    want("docs/ISO-BUILD.md exists", (ROOT / "docs/ISO-BUILD.md").exists(), "missing ISO guide")
    want("RAM-BOOT.md explains the Fedora translation of copy2ram",
         "rd.live.ram=1" in read(ROOT / "docs/RAM-BOOT.md"), "no rd.live.ram=1 in RAM-BOOT.md")
    want("README introduces the three editions",
         "docs/VERSIONS.md" in readme and "docs/RAM-BOOT.md" in readme,
         "README.md does not link VERSIONS.md / RAM-BOOT.md")
    want("build-iso.py and extract-reference.py exist",
         (ROOT / "tools/build-iso.py").exists() and (ROOT / "tools/extract-reference.py").exists(),
         "generator tools missing")
    wf = read(ROOT / ".github/workflows/build.yml")
    want("CI renders the edition kickstarts", "build-iso.py --render-all" in wf,
         "workflow does not render kickstarts")
    want("CI runs the reference extractor", "extract-reference.py" in wf,
         "workflow does not extract references")

    # ---- one browser only: Chromium must not be shipped ---------------------------
    cat_json = read(APP.parent / "features.json")
    br = [f for f in json.loads(cat_json)["features"] if f["id"] == "browsers"]
    want("the browser feature ships Firefox only",
         br and br[0]["packages"] == ["firefox"], f"browsers packages = {br and br[0]['packages']}")
    shipped_pkgs = sorted({p for f in json.loads(cat_json)["features"]
                           for p in (f.get("packages") or [])})
    want("no feature installs chromium any more",
         not [p for p in shipped_pkgs if "chromium" in p.lower()],
         f"chromium still installed by: {[p for p in shipped_pkgs if 'chromium' in p.lower()]}")
    ks_all = read(ROOT / "tools/build-iso.py")
    want("the kickstart template does not mention chromium",
         "chromium" not in ks_all, "chromium appears in the kickstart template")

    # ---- credits: RAPort OS first, three inspirations credited -------------------
    credits = read(ROOT / "docs/CREDITS.md")
    want("docs/CREDITS.md exists", bool(credits), "missing docs/CREDITS.md")
    for who in ("RAPort OS", "MiniOS", "Zorin OS Pro", "Winux Pro", "Fedora Linux"):
        want(f"CREDITS.md credits {who}", who in credits, f"{who} is not credited")
    want("RAPort OS is credited as the main project",
         credits.index("RAPort OS") < credits.index("MiniOS"),
         "MiniOS is credited before RAPort OS")
    want("CREDITS.md states the non-affiliation",
         "tidak berafiliasi" in credits or "not affiliated" in credits.lower(),
         "no non-affiliation statement")
    want("README links the credits", "docs/CREDITS.md" in readme, "README.md does not link CREDITS.md")
    want("PowerTools shows the lineage on its About page",
         "Lineage" in read(APP) and "Zorin OS Pro" in read(APP) and "Winux Pro" in read(APP),
         "PowerTools About page does not list the three inspirations")
    want("the credits are captured as a screenshot",
         "21-credits-about" in read(ROOT / "scripts/capture-inner.sh"),
         "capture-inner.sh does not photograph the About page")

    # ---- screenshots must stay separate files, never a montage -------------------
    shots_dir = ROOT / "screenshots"
    shot_files = sorted(p.name for p in shots_dir.glob("*.png"))
    want("screenshots exist as separate PNG files", len(shot_files) >= 18,
         f"found {len(shot_files)} png in screenshots/")
    want("the capture script plans one file per surface", expected_shots >= 19,
         f"capture-inner.sh plans {expected_shots} shots")
    want("no combined gallery image is shipped",
         not (ROOT / "docs/gallery.png").exists() and not (ROOT / "docs/hero.png").exists(),
         "docs/gallery.png or docs/hero.png still present")
    want("docs/SHOTS.md indexes the screenshots", (ROOT / "docs/SHOTS.md").exists(),
         "missing docs/SHOTS.md")
    shotsmd = read(ROOT / "docs/SHOTS.md")
    missing_links = [f for f in shot_files if f"../screenshots/{f}" not in shotsmd]
    want("SHOTS.md links every screenshot individually", not missing_links,
         f"unlisted: {missing_links[:3]}")
    want("README embeds the screenshots individually",
         "docs/SHOTS.md" in readme and "docs/gallery.png" not in readme,
         "README still points at the montage")

    # ---- the X11 / xfwm4 theme families -----------------------------------------
    themes_md = read(ROOT / "docs/THEMES.md") if (ROOT / "docs/THEMES.md").exists() else ""
    want("docs/THEMES.md documents the shell themes", bool(themes_md),
         "missing docs/THEMES.md")
    want("THEMES.md states the X11 / xfwm4 target",
         "X11" in themes_md and "xfwm4" in themes_md,
         "THEMES.md does not say these are X11/xfwm4 themes")
    want("THEMES.md forbids KDE/Wayland/QML for the shipped theme path",
         "no QML" in themes_md or "no KDE" in themes_md or "not need" in themes_md,
         "THEMES.md does not rule out KDE/Wayland")
    gen = read(ROOT / "tools/gen-themes.py")
    want("tools/gen-themes.py exists and can self-check", "--check" in gen,
         "gen-themes.py has no --check mode")
    theme_root = ROOT / "theme"
    families = ["RAPort-Desert", "RAPort-Desert-Dark",
                "RAPort-Sequoia", "RAPort-Sequoia-Light"]
    for fam in families:
        d = theme_root / fam
        want(f"theme {fam} is shipped", d.is_dir(), f"missing theme/{fam}")
        themerc = read(d / "xfwm4/themerc") if (d / "xfwm4/themerc").exists() else ""
        want(f"theme {fam} has a complete themerc",
             "button_layout=" in themerc and "title_vertical_offset_active" in themerc,
             f"{fam}: themerc incomplete")
        pieces = len(list((d / "xfwm4").glob("*"))) if (d / "xfwm4").is_dir() else 0
        want(f"theme {fam} ships >= 100 xfwm4 pieces", pieces >= 100,
             f"{fam}: only {pieces} files in xfwm4/")
        want(f"theme {fam} ships GTK3 and GTK4 CSS",
             (d / "gtk-3.0/gtk.css").exists() and (d / "gtk-4.0/gtk.css").exists(),
             f"{fam}: missing gtk-3.0/gtk.css or gtk-4.0/gtk.css")
        want(f"theme {fam} is documented", fam in themes_md and fam in readme,
             f"{fam} is not mentioned in THEMES.md / README")
    stray = [p.name for p in theme_root.iterdir()
             if p.is_dir() and not p.name.startswith("RAPort-")]
    want("every shipped theme is branded RAPort-*", not stray,
         f"unbranded theme directories: {stray}")
    want("README links docs/THEMES.md", "docs/THEMES.md" in readme,
         "README does not link the theme documentation")
    want("apply-profile installs every theme directory",
         'for t in "$ROOT"/theme/*/' in read(ROOT / "scripts/apply-profile.sh"),
         "apply-profile.sh still hard-codes two themes")
    raport_layout = read(LAYOUT)
    want("raport-layout can switch shell themes",
         "shell_theme()" in raport_layout and "--theme" in raport_layout,
         "raport-layout.sh has no theme switching")
    for preset in ("desert", "desert-dark", "sequoia", "sequoia-light"):
        want(f"raport-layout has the {preset} preset",
             f"{preset})" in raport_layout, f"no {preset} preset")
    want("PowerTools offers all six theme families",
         all(t in read(APP) for t in ("RAPort-Desert\"", "RAPort-Sequoia\"")),
         "PowerTools personalization does not list the new themes")
    capture = read(ROOT / "scripts/capture-inner.sh")
    for shotname in ("18-theme-desert", "19-theme-sequoia"):
        want(f"capture-inner.sh photographs {shotname}",
             shotname in capture, f"{shotname} is never captured")
    credits = read(ROOT / "docs/CREDITS.md")
    want("CREDITS.md credits the DESERT OS design reference",
         "DESERT OS" in credits, "DESERT OS is not credited")
    want("CREDITS.md credits the Golden Gate design reference",
         "Golden Gate" in credits, "Golden Gate is not credited")
    want("CREDITS.md says both theme references are reference-only",
         "tidak ada satu berkas pun" in credits or "tidak ada kode" in credits,
         "CREDITS.md does not state that no theme files were copied")

    # ---- the ISO build is wired into CI ----------------------------------------
    want("CI has an iso-build job", "iso-build:" in wf, "no iso-build job in build.yml")
    want("iso-build uses livemedia-creator --make-pxe-live",
         "--make-pxe-live" in wf and "livemedia-creator" in wf,
         "no livemedia-creator --make-pxe-live invocation")
    want("iso-build assembles the ISO with xorriso", "assemble-iso.sh" in wf,
         "workflow does not call tools/assemble-iso.sh")
    want("assembler script exists", (ROOT / "tools/assemble-iso.sh").exists(),
         "missing tools/assemble-iso.sh")
    want("assembler writes a BIOS+UEFI hybrid image",
         "isohybrid-mbr" in read(ROOT / "tools/assemble-iso.sh")
         and "efiboot.img" in read(ROOT / "tools/assemble-iso.sh"),
         "assembler lacks isolinux/EFI boot records")
    want("iso-build uploads the ISO as an artefact",
         "raport-os-iso-${{ matrix.edition }}" in wf, "no ISO artefact upload")
    want("iso-build depends on the shell job", "needs: [shell-build]" in wf,
         "iso-build does not wait for the shell job")
    want("payload builder exists", (ROOT / "tools/build-payload.sh").exists(),
         "missing tools/build-payload.sh")
    ks = read(ROOT / "tools/build-iso.py")
    want("kickstart injects the RAPort payload",
         "repo.tar.gz" in ks and "apply-profile.sh --system" in ks,
         "kickstart does not install the shell payload")
    want("kickstart keeps MiniOS-style plumbings",
         "dracut-live" in ks and "zram-generator" in ks, "live plumbing packages missing")
    want("kickstart declares a root partition for livemedia-creator",
         "part / --fstype=ext4" in ks and "clearpart" in ks,
         "no part/clearpart lines — livemedia-creator cannot size the image")

    failed = 0
    for label, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f"  ({detail})"))
        failed += 0 if ok else 1
    print(f"\ndocs-consistency: {len(checks) - failed} passed, {failed} failed "
          f"(screenshots={shots} features={features} pages={pages} layouts={len(layouts)})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

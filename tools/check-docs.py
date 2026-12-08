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
    want(f"LAPORAN screenshot count = {shots}",
         f"{shots} screenshot" in laporan, "docs/LAPORAN-ID.md mentions a different screenshot count")
    want(f"LAPORAN catalogue size = {features}",
         f"{features} fitur" in laporan, "docs/LAPORAN-ID.md mentions a different catalogue size")
    want(f"LAPORAN layout count = {len(layouts)}",
         f"{len(layouts)} preset" in laporan, "docs/LAPORAN-ID.md mentions a different layout count")
    want("Zorin matrix documents every layout",
         all(f"`{k}`" in zorin for k in layouts),
         "docs/FEATURE-MATRIX-ZORIN.md is missing: " +
         ", ".join(k for k in layouts if f"`{k}`" not in zorin))
    want("README mentions the layout switcher",
         "raport-layout" in readme, "README.md does not document raport-layout")

    # no stale numbers anywhere: any "<n> screenshot" / "<n> halaman" / "<n> fitur" /
    # "<n> gambar" / "<n> preset" that disagrees with the source of truth is an error
    truth = {"screenshot": shots, "halaman": pages, "fitur": features,
             "gambar": shots, "preset": len(layouts)}
    for doc_name, text in (("README.md", readme), ("docs/LAPORAN-ID.md", laporan),
                           ("docs/FEATURE-MATRIX.md", matrix),
                           ("docs/FEATURE-MATRIX-ZORIN.md", zorin)):
        for word, good in truth.items():
            stale = sorted({int(n) for n in re.findall(rf"(\d+)\s+{word}", text)
                            if int(n) != good and int(n) < 100})
            want(f"{doc_name}: no stale '{word}' count {stale or ''}".strip(),
                 not stale, f"stale {word} counts {stale} (should be {good})")

    failed = 0
    for label, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f"  ({detail})"))
        failed += 0 if ok else 1
    print(f"\ndocs-consistency: {len(checks) - failed} passed, {failed} failed "
          f"(screenshots={shots} features={features} pages={pages} layouts={len(layouts)})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

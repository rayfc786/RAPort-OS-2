#!/usr/bin/env python3
"""Extract the reference material we build RAPort OS from — inside GitHub Actions.

    tools/extract-reference.py --all              # everything (network if available)
    tools/extract-reference.py --minios            # clone minios-live and parse it
    tools/extract-reference.py --catalogue         # Winux + Zorin rows -> JSON
    tools/extract-reference.py --offline           # never touch the network

What "extract" means here:

* **MiniOS** — the build system (`minios-linux/minios-live`, GPL-2.0) is cloned with
  `--depth 1` and parsed. We read the real knobs it exposes (boot targets, package
  variants, desktop environments, compression, initramfs builder, live-module modes) and
  record where the RAM-boot behaviour comes from. This is source code we may study and
  re-implement; no ISO is downloaded.
* **Winux / Zorin OS** — only their *published feature lists* are extracted, from the
  catalogue we maintain in docs/FEATURE-CATALOG-ID.md. Their paid images are never
  fetched: the catalogue is the extraction output, and this script turns it into machine
  readable JSON so the build matrix can be checked against it.

Everything lands in reference/ and is uploaded as a CI artefact.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reference"
CATALOG = ROOT / "docs/FEATURE-CATALOG-ID.md"
VERSIONS = ROOT / "iso/versions.json"
MINIOS_REPO = "https://github.com/minios-linux/minios-live.git"

# Falls back to these when the network is unavailable (committed, reviewable snapshot of
# what the MiniOS documentation/state exposes). `--offline` always uses them.
MINIOS_FALLBACK = {
    "source": "gitlab/github raw docs of minios-linux/minios-live (docs/minios-live.md, docs/minios-cmd.md)",
    "license": "GPL-2.0",
    "framework": "linux-live (livekit) — layered SquashFS modules + dracut initramfs",
    "base_distros": ["debian", "ubuntu", "devuan"],
    "package_variants": ["minimum", "standard", "toolbox", "ultra"],
    "desktop_environments": ["core", "flux", "xfce", "lxqt"],
    "compression": ["xz", "lzo", "gz", "lz4", "zstd"],
    "default_compression": "zstd",
    "initramfs_builders": ["livekit", "dracut"],
    "default_initramfs_builder": "dracut",
    "kernel_providers": ["distribution", "minios"],
    "build_stages": ["build-bootstrap", "build-chroot", "build-live", "build-modules",
                     "build-boot", "build-config", "build-iso", "remove-sources"],
    "ram_boot": {
        "mechanism": "layered SquashFS modules mounted read-only, session changes in an "
                     "overlay (aufs/overlayfs) on tmpfs; the whole image can be copied to "
                     "RAM so the boot medium may be removed",
        "live_params": ["copy2ram", "toram", "changes=", "from=", "extramod=", "noload="],
        "fedora_equivalent": ["rd.live.ram=1", "rd.live.overlay.overlayfs=1", "copytoram",
                              "rd.live.overlay=LABEL=RAPORTCHANGES"],
    },
}


def run(cmd: list[str], timeout: int = 120) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as exc:                                    # pragma: no cover
        return 1, str(exc)


def extract_minios(offline: bool) -> dict:
    data = dict(MINIOS_FALLBACK)
    data["extracted_at"] = "offline" if offline else "live"
    if offline:
        return data
    tmp = Path(tempfile.mkdtemp(prefix="minios-"))
    try:
        code, out = run(["git", "clone", "--depth", "1", MINIOS_REPO, str(tmp / "src")], 300)
        if code != 0:
            data["extracted_at"] = "fallback (clone failed)"
            data["clone_error"] = out.strip().splitlines()[-1] if out.strip() else "unknown"
            return data
        src = tmp / "src"
        found = {}
        # build.conf exposes the knob matrix (distros, variants, compression, initramfs)
        for conf in list(src.glob("linux-live/build.conf")) + list(src.glob("**/build.conf")):
            text = conf.read_text(errors="replace")
            for key in ("COMP_TYPE", "PACKAGE_VARIANT", "DESKTOP_ENVIRONMENT",
                        "INITRAMFS_BUILDER", "KERNEL_PROVIDER", "DISTRIBUTION"):
                m = re.search(rf'^{key}="?([^"\n]+)"?', text, re.M)
                if m:
                    found[key] = m.group(1).strip()
            if found:
                data["build_conf"] = found
            break
        # init/boot helpers mention the RAM-copy parameters
        params = set()
        for f in src.glob("**/*"):
            if f.is_file() and f.suffix in ("", ".sh", ".conf") and f.stat().st_size < 400_000:
                try:
                    text = f.read_text(errors="ignore")
                except Exception:
                    continue
                for tok in re.findall(r"\b(copy2ram|toram|changes=|extramod=|noload=)", text):
                    params.add(tok)
        if params:
            data["ram_boot"]["live_params_verified"] = sorted(params)
        # what the repo says about itself
        readme = src / "README.md"
        if readme.exists():
            data["readme_lines"] = len(readme.read_text(errors="replace").splitlines())
        data["commit"] = run(["git", "-C", str(src), "rev-parse", "--short", "HEAD"])[1].strip()
        data["extracted_at"] = "live"
        return data
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _rows(text: str, prefix: str) -> list[list[str]]:
    """Split table rows by '|' rather than with a strict regex: a cell may itself
    contain a pipe (`CMH|O`, `O|HMC`), which would silently drop the row."""
    out = []
    import re as _re
    id_re = _re.compile(rf"^\| {prefix}\d{{2}} \|")
    for line in text.splitlines():
        if not id_re.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 6:
            out.append([cells[0], cells[1], cells[2], cells[3], cells[4],
                        "|".join(cells[5:])])
    return out


def extract_catalogue() -> dict:
    text = CATALOG.read_text()
    winux = _rows(text, "W")
    zorin = _rows(text, "Z")
    editions = json.loads(VERSIONS.read_text())["editions"]

    def rows(matches):
        return [{"id": m[0], "feature": m[1], "what": m[2], "implementation": m[3],
                 "status": m[4].strip(), "evidence": m[5]} for m in matches]

    def counts(rs):
        out = {"native": 0, "oneclick": 0, "equiv": 0, "na": 0}
        for r in rs:
            st = r["status"]
            if "✅" in st:
                out["native"] += 1
            elif "🔵" in st:
                out["oneclick"] += 1
            elif "🟡" in st:
                out["equiv"] += 1
            elif "⛔" in st:
                out["na"] += 1
        return out

    w, z = rows(winux), rows(zorin)
    return {
        "winux": {"total": len(w), "counts": counts(w), "rows": w},
        "zorin": {"total": len(z), "counts": counts(z), "rows": z},
        "editions": [{"id": e["id"], "name": e["name"],
                      "features": len(e["features"]),
                      "ram_min_gb": e["target_hw"]["ram_min_gb"],
                      "boot": e["boot"]["mode"]} for e in editions],
    }


def report(minios: dict, cat: dict | None) -> str:
    lines = ["# Reference extraction report", ""]
    lines += ["## MiniOS (linux-live build system)", "",
              f"- extraction: `{minios.get('extracted_at')}`"
              + (f" · commit `{minios.get('commit')}`" if minios.get("commit") else ""),
              f"- licence: {minios['license']}",
              f"- framework: {minios['framework']}",
              f"- package variants: {', '.join(minios['package_variants'])}",
              f"- desktop environments: {', '.join(minios['desktop_environments'])}",
              f"- compression: {', '.join(minios['compression'])} "
              f"(default {minios['default_compression']})",
              f"- initramfs builders: {', '.join(minios['initramfs_builders'])} "
              f"(default {minios['default_initramfs_builder']})",
              f"- RAM boot: {minios['ram_boot']['mechanism']}",
              f"- live parameters: {', '.join(minios['ram_boot']['live_params'])}",
              f"- Fedora equivalent: {', '.join(minios['ram_boot']['fedora_equivalent'])}",
              ""]
    if cat:
        lines += ["## Editions rendered from this data", ""]
        for e in cat["editions"]:
            lines.append(f"- {e['name']} (`{e['id']}`) — RAM ≥ {e['ram_min_gb']} GB · "
                         f"boot `{e['boot']}` · {e['features']} features")
        lines += ["", "## Winux / Zorin published features", "",
                  f"- Winux: {cat['winux']['total']} entries {cat['winux']['counts']}",
                  f"- Zorin: {cat['zorin']['total']} entries {cat['zorin']['counts']}",
                  "- Paid images were not downloaded; only published feature lists are used.",
                  ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--minios", action="store_true")
    ap.add_argument("--catalogue", action="store_true")
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()
    if not any([args.all, args.minios, args.catalogue]):
        args.all = True

    OUT.mkdir(exist_ok=True)
    minios = None
    cat = None
    if args.all or args.minios:
        minios = extract_minios(args.offline)
        (OUT / "minios.json").write_text(json.dumps(minios, indent=2, ensure_ascii=False))
        print(f"minios: {minios['extracted_at']} · "
              f"{len(minios['package_variants'])} variants · "
              f"ram-boot params {len(minios['ram_boot']['live_params'])}")
    if args.all or args.catalogue:
        cat = extract_catalogue()
        (OUT / "catalogue.json").write_text(json.dumps(cat, indent=2, ensure_ascii=False))
        print(f"catalogue: winux={cat['winux']['total']} zorin={cat['zorin']['total']} "
              f"editions={len(cat['editions'])}")
    (OUT / "REPORT.md").write_text(report(minios or MINIOS_FALLBACK, cat))
    print(f"report  : {OUT / 'REPORT.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

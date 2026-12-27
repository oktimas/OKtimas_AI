#!/usr/bin/env python3
"""Index every upstream source copy on the 15 GB drives and upgrade licence truth.

Reads, per repo:
  * `_archives/<owner>__<repo>.tar.gz` + sidecar JSON (archive mode)
  * extracted `<owner>__<repo>/` dirs carrying `.oktimas_source_snapshot.json` or
    `.oktimas_clone_ok`

For archives whose sidecar has no licence yet, the licence is read straight from
the tarball (no extraction).  The manifest gets `clone_status`, `clone_path` and
— only when a real LICENSE file matched a known signature — `license`,
`license_verified: true`, `license_detail`.

    python scripts/index_source_archives.py --roots E Q Y Z
    python scripts/index_source_archives.py --roots E Q Y Z --dry-run
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.apply_clone_licenses_920 import classify, read_license  # noqa: E402

SPECS = ROOT / "brain" / "data" / "empire_specs.json"
INDEX = ROOT / "repo_sync" / "state" / "source_index.json"


def tar_license(path: Path) -> tuple[str, str, str]:
    try:
        with tarfile.open(path, "r:gz") as tar:
            names = tar.getnames()
            hits = [n for n in names if n.split("/")[-1].upper().startswith(
                ("LICENSE", "COPYING", "LICENCE", "UNLICENSE"))]
            for name in hits[:3]:
                try:
                    member = tar.getmember(name)
                    if member.size > 300_000:
                        continue
                    text = tar.extractfile(member).read().decode("utf-8", "replace")
                except Exception:  # noqa: BLE001
                    continue
                spdx, reason = classify(text)
                if spdx:
                    return name.split("/")[-1], spdx, reason
            return (hits[0].split("/")[-1] if hits else ""), "", "no known licence signature"
    except Exception as exc:  # noqa: BLE001
        return "", "", f"tar error: {exc}"


def scan(root: Path) -> list[dict]:
    rows: list[dict] = []
    if not root.is_dir():
        return rows
    arch_dir = root / "_archives"
    if arch_dir.is_dir():
        for side in sorted(arch_dir.glob("*.json")):
            try:
                meta = json.loads(side.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                continue
            tar = side.with_suffix("").with_suffix(".tar.gz")
            if not tar.exists():
                tar = arch_dir / (side.stem + ".tar.gz")
            if not tar.exists():
                continue
            slug = meta.get("slug", "")
            lic = meta.get("license", "")
            if lic in ("", "unverified"):
                name, spdx, detail = tar_license(tar)
                meta["license_file"] = name
                meta["license"] = spdx or "unverified"
                meta["license_detail"] = detail
                if spdx:
                    side.write_text(json.dumps(meta, indent=1), encoding="utf-8")
            rows.append({"slug": slug, "drive": root.drive or str(root), "kind": "archive",
                         "path": str(tar), "bytes": int(meta.get("bytes") or tar.stat().st_size),
                         "branch": meta.get("branch", ""),
                         "license": meta.get("license", "unverified"),
                         "license_file": meta.get("license_file", ""),
                         "license_detail": meta.get("license_detail", "")})
    for child in root.iterdir():
        if not child.is_dir() or child.name.startswith("_"):
            continue
        if "__" not in child.name:
            continue
        marker = (child / ".oktimas_source_snapshot.json").exists()
        gmarker = (child / ".oktimas_clone_ok").exists()
        if not (marker or gmarker):
            continue
        owner, _, repo = child.name.partition("__")
        slug = f"{owner}/{repo}"
        name, text = read_license(child)
        spdx, reason = classify(text) if text else ("", "")
        rows.append({"slug": slug, "drive": root.drive or str(root),
                     "kind": "git-clone" if gmarker else "extracted",
                     "path": str(child), "bytes": 0, "branch": "",
                     "license": spdx or "unverified", "license_file": name,
                     "license_detail": reason})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--roots", nargs="*", default=["E", "Q", "Y", "Z"])
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    all_rows: list[dict] = []
    for letter in args.roots:
        r = Path(f"{letter}:\\OKTIMAS_REPOS")
        try:
            got = scan(r)
        except OSError as exc:
            print(f"{letter}: skipped ({exc})")
            continue
        print(f"{letter}: {len(got)} source copies")
        all_rows.extend(got)

    by_slug: dict[str, dict] = {}
    for row in all_rows:
        key = row["slug"].lower()
        if not key:
            continue
        old = by_slug.get(key)
        if old is None or (row["license"] != "unverified" and old["license"] == "unverified"):
            by_slug[key] = row

    manifest = json.loads(SPECS.read_text(encoding="utf-8"))
    m_by = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}
    matched = upgraded = 0
    for key, row in by_slug.items():
        spec = m_by.get(key)
        if spec is None:
            continue
        matched += 1
        spec["clone_status"] = row["kind"]
        spec["clone_path"] = row["path"]
        if row["license"] not in ("", "unverified"):
            spec["license"] = row["license"]
            spec["license_verified"] = True
            spec["license_detail"] = row["license_detail"]
            spec["link_status"] = "ok"
            upgraded += 1

    payload = {"updated": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
               "roots": args.roots, "count": len(by_slug), "rows": by_slug}
    if not args.dry_run:
        INDEX.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
        tmp = SPECS.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, SPECS)
    print(f"source copies indexed: {len(by_slug)} | manifest rows matched: {matched} "
          f"| licence verified: {upgraded}")
    print("index:", INDEX)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

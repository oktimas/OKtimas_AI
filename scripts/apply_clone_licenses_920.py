#!/usr/bin/env python3
"""Upgrade licence truth for list #920 rows from the real LICENSE files on disk.

The seeded manifest says ``unverified`` for every new row — that is honest but
not useful.  This script walks the clones that actually exist (D:\\OKTIMAS_REPOS,
F:\\OKTIMAS_REPOS, workspace repos/), reads the repo's own ``LICENSE`` /
``COPYING`` file from the *working tree*, and classifies it from signature
phrases.  Nothing is guessed: a row whose license file cannot be read stays
``unverified`` and keeps a note saying why.

It also records clone truth for the row:

    clone_status   cloned | metadata-only | missing
    clone_path     where the clone lives
    link_status    ok (clone proves the upstream exists)

    python scripts/apply_clone_licenses_920.py --dry-run
    python scripts/apply_clone_licenses_920.py
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_920 as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
SYNC_ROOTS = [Path(r"D:\OKTIMAS_REPOS"), Path(r"F:\OKTIMAS_REPOS")]
WORKSPACE_DIRS = ["repos", "external", "external_clones", "vendor", "_vendor", "integrations"]

LICENSE_FILE_RE = re.compile(r"^(licen[cs]e|copying|copyright|notice|unlicense)(\.|$)", re.I)

# (SPDX id, [signature phrases that must ALL appear]) — ordered, most specific first
RULES: list[tuple[str, tuple[str, ...]]] = [
    ("AGPL-3.0", ("gnu affero general public license", "version 3")),
    ("LGPL-3.0", ("gnu lesser general public license", "version 3")),
    ("LGPL-2.1", ("gnu lesser general public license", "version 2.1")),
    ("GPL-3.0", ("gnu general public license", "version 3")),
    ("GPL-2.0", ("gnu general public license", "version 2")),
    ("Apache-2.0", ("apache license", "version 2.0")),
    ("MPL-2.0", ("mozilla public license", "2.0")),
    ("EPL-2.0", ("eclipse public license", "2.0")),
    ("BSL-1.0", ("boost software license",)),
    ("Unlicense", ("this is free and unencumbered software released into the public domain",)),
    ("CC0-1.0", ("cc0 1.0 universal",)),
    ("MIT", ("permission is hereby granted, free of charge", "without restriction")),
    ("BSD-3-Clause", ("redistribution and use in source and binary forms", "neither the name")),
    ("BSD-2-Clause", ("redistribution and use in source and binary forms", "this list of conditions")),
    ("ISC", ("permission to use, copy, modify, and/or distribute this software",)),
    ("Zlib", ("altered source versions must be plainly marked",)),
    ("Artistic-2.0", ("the artistic license 2.0",)),
]


def classify(text: str) -> tuple[str, str]:
    """Return (spdx-ish id, reason). Empty id when no rule matches."""
    low = text.lower()
    if not low.strip():
        return "", "license file is empty"
    for spdx, phrases in RULES:
        if all(p in low for p in phrases):
            return spdx, "matched signature phrases: " + ", ".join(phrases)
    # a bare "MIT License" heading is still MIT
    if re.search(r"\bmit license\b", low) and "permission is hereby granted" in low:
        return "MIT", "matched MIT heading + grant sentence"
    return "", "no known license signature matched"


def clone_roots() -> dict[str, Path]:
    """normalized owner__repo -> path."""
    idx: dict[str, Path] = {}
    for root in SYNC_ROOTS:
        if not root.is_dir():
            continue
        try:
            for child in root.iterdir():
                if child.is_dir() and "__" in child.name:
                    idx.setdefault(child.name.lower(), child)
        except OSError:
            continue
    for name in WORKSPACE_DIRS:
        base = ROOT / name
        if not base.is_dir():
            continue
        for child in base.iterdir():
            if child.is_dir() and "__" in child.name:
                idx.setdefault(child.name.lower(), child)
    return idx


def read_license(repo_dir: Path) -> tuple[str, str]:
    """(file name, text) from the clone's working tree, or ('','')."""
    try:
        entries = sorted(repo_dir.iterdir(), key=lambda p: p.name)
    except OSError:
        return "", ""
    for entry in entries:
        if entry.is_file() and LICENSE_FILE_RE.match(entry.name):
            try:
                return entry.name, entry.read_text(encoding="utf-8", errors="replace")[:20000]
            except OSError:
                continue
    return "", ""


def is_metadata_only(repo_dir: Path) -> bool:
    """A blobless --no-checkout clone has a .git but (almost) no working tree."""
    try:
        visible = [p for p in repo_dir.iterdir() if p.name != ".git"]
    except OSError:
        return False
    return len(visible) == 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", help="write per-row license audit here")
    args = ap.parse_args()

    manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}
    roots = clone_roots()

    audit, changed = [], 0
    for row in ub.repo_rows():
        slug = row["slug"]
        spec = by_slug.get(slug.lower())
        if spec is None:
            continue
        owner, _, repo = slug.partition("/")
        path = roots.get(f"{owner}__{repo}".lower())
        entry = {"num": row["num"], "slug": slug, "clone": str(path) if path else ""}
        if not path:
            entry.update({"clone_status": "missing", "license": "unverified",
                          "license_detail": "no clone on disk yet"})
            audit.append(entry)
            continue
        if is_metadata_only(path):
            entry.update({"clone_status": "metadata-only", "license": "unverified",
                          "license_detail": "metadata-only clone: working tree empty, "
                                            "run `git -C <path> sparse-checkout set .` to read LICENSE"})
        else:
            name, text = read_license(path)
            spdx, reason = classify(text)
            entry.update({
                "clone_status": "cloned",
                "license_file": name,
                "license": spdx or "unverified",
                "license_detail": reason if spdx else f"{name or 'no license file'}: {reason}",
                "first_line": (text.splitlines()[0][:120] if text else ""),
            })
        entry["link_status"] = "ok"
        audit.append(entry)
        if not args.dry_run:
            spec["clone_status"] = entry["clone_status"]
            spec["clone_path"] = entry["clone"]
            spec["link_status"] = "ok"
            if entry.get("license") and entry["license"] != "unverified":
                spec["license"] = entry["license"]
                spec["license_verified"] = True
                spec["license_detail"] = entry["license_detail"]
                changed += 1
            elif entry.get("license_detail"):
                spec["license_detail"] = entry["license_detail"]

    verified = sum(1 for a in audit if a.get("license") not in ("", "unverified"))
    print(f"rows checked: {len(audit)} | licence verified: {verified} | upgraded this run: {changed}")
    by_status: dict[str, int] = {}
    for a in audit:
        by_status[a.get("clone_status", "?")] = by_status.get(a.get("clone_status", "?"), 0) + 1
    print("clone status:", by_status)
    if args.json:
        Path(args.json).write_text(json.dumps(audit, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"audit written: {args.json}")
    if args.dry_run:
        print("dry-run: manifest not written")
        return 0
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    import os
    os.replace(tmp, SPECS_FILE)
    print(f"manifest updated: {SPECS_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

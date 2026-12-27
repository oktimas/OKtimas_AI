#!/usr/bin/env python3
"""Upgrade licence truth for batch 650m from the REAL licence file in the clone.

Honesty rule: a row only becomes `license_verified: true` when this script read
an actual licence file out of the local clone (source clone) or out of
`git show HEAD:LICENSE` inside the metadata clone.  Everything else keeps
`license_source: api-metadata` and `license_verified: false` — no guessing.

    python scripts/apply_650m_licenses.py --dry-run
    python scripts/apply_650m_licenses.py
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650m as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
META_DIR = Path(r"C:\OKTIMAS_REPOS_650M")
SRC_DIR = Path(r"C:\OKTIMAS_REPOS_650M_SRC")
STATE = ROOT / "repo_sync" / "state" / "clone_650m.json"

# ordered: the first pattern that matches the licence text wins
PATTERNS = (
    ("Apache-2.0", r"apache license[,\s]+version 2\.0"),
    ("AGPL-3.0", r"gnu affero general public license[\s\S]{0,80}version 3"),
    ("LGPL-3.0", r"gnu lesser general public license[\s\S]{0,80}version 3"),
    ("LGPL-2.1", r"gnu lesser general public license[\s\S]{0,80}version 2\.1"),
    ("GPL-3.0", r"gnu general public license[\s\S]{0,80}version 3"),
    ("GPL-2.0", r"gnu general public license[\s\S]{0,80}version 2"),
    ("MPL-2.0", r"mozilla public license[,\s]+version 2\.0"),
    ("BSD-3-Clause", r"redistribution and use in source and binary forms[\s\S]{0,400}"
                     r"neither the name"),
    ("BSD-2-Clause", r"redistribution and use in source and binary forms"),
    ("MIT", r"permission is hereby granted, free of charge"),
    ("ISC", r"permission to use, copy, modify, and/or distribute"),
    ("Unlicense", r"this is free and unencumbered software released into the public domain"),
    ("CC0-1.0", r"cc0 1\.0 universal"),
    ("CC-BY-4.0", r"creative commons attribution 4\.0"),
    ("CC-BY-SA-4.0", r"creative commons attribution-sharealike 4\.0"),
    ("EPL-2.0", r"eclipse public license[,\s]+v? ?2\.0"),
    ("BSL-1.0", r"boost software license"),
    ("Zlib", r"zlib license"),
    ("Artistic-2.0", r"artistic license 2\.0"),
)

LICENCE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md",
                 "COPYING", "COPYING.md", "COPYING.txt", "LICENSE-MIT", "LICENSE-APACHE")


def classify(text: str) -> str:
    low = " ".join(text.lower().split())
    for spdx, pattern in PATTERNS:
        if re.search(pattern, low):
            return spdx
    return ""


def read_from_source(path: Path) -> tuple[str, str]:
    for name in LICENCE_NAMES:
        f = path / name.strip()
        if f.is_file():
            try:
                return f.name, f.read_text(encoding="utf-8", errors="ignore")[:20000]
            except Exception:
                continue
    return "", ""


def read_from_meta(path: Path) -> tuple[str, str]:
    """Read a licence file out of a `--filter=tree:0` bare clone.

    Such a clone has no trees locally, so `git ls-tree` would lazily fetch from
    the remote (one network round-trip per repo — measured minutes for 600
    repos).  We only ever call this for repos that ALSO have a real source
    clone; if the blobs are missing we return empty and the row keeps its
    `api-metadata` source instead of a guess.
    """
    try:
        listing = subprocess.run(["git", "-C", str(path), "ls-tree", "-r", "--name-only", "HEAD"],
                                 capture_output=True, text=True, timeout=20).stdout.splitlines()
    except Exception:
        return "", ""
    for name in listing:
        base = name.rsplit("/", 1)[-1].upper()
        if base in {n.strip().upper() for n in LICENCE_NAMES}:
            proc = subprocess.run(["git", "-C", str(path), "show", f"HEAD:{name}"],
                                  capture_output=True, text=True, timeout=60)
            if proc.returncode == 0:
                return name, proc.stdout[:20000]
    return "", ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"rows": {}}
    rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug = {str(r.get("slug", "")).lower(): r for r in rows if isinstance(r, dict)}

    verified = examined = 0
    for row in ub.repo_rows():
        slug = row["slug"]
        entry = by_slug.get(slug.lower())
        if entry is None or str(entry.get("list_id")) != "650m":
            continue
        meta_state = state.get("rows", {}).get(slug.lower(), {})
        name = text = ""
        if meta_state.get("phase_src") == "ok":
            name, text = read_from_source(SRC_DIR / slug.replace("/", "__", 1))
        if not text:
            continue
        examined += 1
        spdx = classify(text)
        if not spdx:
            continue
        entry["license"] = spdx
        entry["license_verified"] = True
        entry["license_source"] = "file" if meta_state.get("phase_src") == "ok" else "git-show"
        entry["license_detail"] = f"{name}: {spdx}"
        verified += 1

    print(f"examined={examined} verified={verified} (of {len(ub.repo_rows())} resolved rows)")
    if args.dry_run:
        print("dry-run: nothing written")
        return 0
    if verified:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = SPECS_FILE.with_suffix(f".json.{stamp}")
        backup.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
        SPECS_FILE.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {SPECS_FILE.name} (backup {backup.name})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

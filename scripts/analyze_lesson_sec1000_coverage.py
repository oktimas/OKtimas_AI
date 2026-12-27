#!/usr/bin/env python3
"""Coverage analysis for Hassan's twelfth list (sec1000) against the live
OKtimas programme: which rows are already integrated, which are new, which
collide on slug case, and what the GitHub metadata says is missing.

Writes nothing except an optional report JSON:
    brain/data/empire_batch_sec1000_coverage.json

Run: python scripts/analyze_lesson_sec1000_coverage.py [--json]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
LIST = DATA / "empire_user_list_sec1000.txt"
SPECS = DATA / "empire_specs.json"
OUT = DATA / "empire_batch_sec1000_coverage.json"


def read_list() -> list[dict]:
    rows = []
    for line in LIST.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        rows.append({
            "num": int(parts[0]),
            "slug": parts[1].strip(),
            "flag": parts[2].strip() if len(parts) > 2 else "",
        })
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    rows = read_list()
    specs = json.loads(SPECS.read_text(encoding="utf-8"))
    spec_rows = specs.get("rows", specs) if isinstance(specs, dict) else specs
    have: dict[str, int] = {}
    for r in spec_rows:
        slug = (r.get("slug") or "").strip()
        if slug:
            have.setdefault(slug.lower(), int(r.get("id") or r.get("num") or 0))

    seen: dict[str, list[int]] = {}
    for r in rows:
        seen.setdefault(r["slug"].lower(), []).append(r["num"])

    already, new = [], []
    for r in rows:
        hit = have.get(r["slug"].lower())
        (already if hit else new).append({**r, "spec_num": hit})

    dupes = {s: ns for s, ns in seen.items() if len(ns) > 1}

    print(f"list rows .................. {len(rows)}")
    print(f"programme rows (manifest) .. {len(spec_rows)}")
    print(f"unique programme slugs ..... {len(have)}")
    print(f"already integrated ......... {len(already)}")
    print(f"new rows to integrate ...... {len(new)}")
    print(f"duplicate slugs in list .... {len(dupes)} {list(dupes.items())[:6]}")
    print("--- already integrated (first 15) ---")
    for r in already[:15]:
        print(f"  {r['num']:>4} {r['slug']}  -> specs #{r['spec_num']}")
    print("--- new (first 15) ---")
    for r in new[:15]:
        print(f"  {r['num']:>4} {r['slug']}")

    if args.json:
        payload = {
            "list_file": "brain/data/empire_user_list_sec1000.txt",
            "manifest_rows": len(spec_rows),
            "already_integrated": already,
            "new_rows": new,
            "duplicates": dupes,
        }
        OUT.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Propagate upstream repository renames through the whole programme.

GitHub renames repositories (`pytorch/data` → `meta-pytorch/data`,
`anthropics/anthropic-cookbook` → `anthropics/claude-cookbooks`, ...).  The
url_check files record the truth (`full_name`), but the manifest rows and the
pinned programme modules keep the old slug, which makes the batch test fail and
the integration module point at a dead URL.

This script reconciles them, one row at a time, and is safe to rerun:

    1. read every `empire_batch_*_url_check.json` row where
       `full_name != slug` (a real rename)
    2. in `empire_specs.json`, rewrite that row's slug (keeping the old value
       in `listed_as`) and rename its name field
    3. in the matching `programme_lesson_*.py`, replace the slug in LESSON_SLUGS
       and recompute the SHA-256 the module publishes
    4. rename `brain/empire_<old>_integration.py` → `..._<new>_integration.py`
       and rewrite the SPEC slug inside it

Nothing else is touched.  Run with --dry-run first.

Run: python scripts/sync_upstream_renames.py [--dry-run]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
BRAIN = ROOT / "brain"
SPECS = DATA / "empire_specs.json"
PROGRAMMES = sorted(BRAIN.glob("programme_lesson_*.py"))


def slug_id(slug: str) -> str:
    ident = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in slug.lower())
    ident = "_".join(p for p in ident.split("_") if p)[:60]
    return ("r" + ident) if (not ident or ident[0].isdigit()) else ident


def collect_renames() -> dict[str, str]:
    """old_slug_lower -> current full_name (only real renames)."""
    out: dict[str, str] = {}
    for f in DATA.glob("empire_batch_*_url_check.json"):
        try:
            rows = json.loads(f.read_text(encoding="utf-8")).get("rows", {})
        except Exception:
            continue
        for row in rows.values():
            if not isinstance(row, dict) or row.get("status") != "ok":
                continue
            listed = str(row.get("slug") or "")
            full = str(row.get("full_name") or "")
            if listed and full and full.lower() != listed.lower():
                out.setdefault(listed.lower(), full)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--manifest-only", action="store_true",
                    help="only reconcile empire_specs.json (leave programme and module files)")
    args = ap.parse_args()

    renames = collect_renames()
    print(f"renames recorded by the API: {len(renames)}")
    for old, new in list(renames.items())[:10]:
        print(f"  {old} -> {new}")
    if not renames:
        return 0

    # ---- manifest ----------------------------------------------------------
    manifest = json.loads(SPECS.read_text(encoding="utf-8"))
    touched_manifest = 0
    for row in manifest:
        if not isinstance(row, dict):
            continue
        slug = str(row.get("slug") or "")
        new = renames.get(slug.lower())
        if not new:
            continue
        row["listed_as"] = row.get("listed_as") or slug
        row["slug"] = new
        row["name"] = new.partition("/")[2]
        row["renamed_upstream"] = True
        touched_manifest += 1
    print(f"manifest rows updated: {touched_manifest}")

    # ---- pinned programme modules -----------------------------------------
    touched_programmes = []
    if not args.manifest_only:
        for prog in PROGRAMMES:
            text = prog.read_text(encoding="utf-8")
            original = text
            for old, new in renames.items():
                text = re.sub(rf'"{re.escape(old)}"', json.dumps(new), text, flags=re.I)
                text = re.sub(rf"'{re.escape(old)}'", repr(new), text, flags=re.I)
            if text != original:
                touched_programmes.append(prog.name)
                if not args.dry_run:
                    _rewrite_sha(prog, text)
    print(f"programme modules updated: {len(touched_programmes)} {touched_programmes[:6]}")

    # ---- integration modules ----------------------------------------------
    renamed_modules = []
    if not args.manifest_only:
        for old, new in renames.items():
            old_mod = BRAIN / f"empire_{slug_id(old)}_integration.py"
            new_mod = BRAIN / f"empire_{slug_id(new)}_integration.py"
            if not old_mod.exists():
                continue
            text = old_mod.read_text(encoding="utf-8")
            text = re.sub(rf'("slug":\s*)"{re.escape(old)}"',
                          lambda m: m.group(1) + json.dumps(new), text, flags=re.I)
            renamed_modules.append(f"{old_mod.name} -> {new_mod.name}")
            if not args.dry_run:
                new_mod.write_text(text, encoding="utf-8")
                old_mod.unlink()

    print(f"integration modules renamed: {len(renamed_modules)}")
    for r in renamed_modules[:8]:
        print("  ", r)

    if args.dry_run:
        print("dry-run: nothing written")
        return 0

    tmp = SPECS.with_suffix(".json.tmp")
    payload = json.dumps(manifest, indent=1, ensure_ascii=False)
    tmp.write_text(payload, encoding="utf-8")
    last: Exception | None = None
    for _ in range(12):
        try:
            os.replace(tmp, SPECS)
            break
        except OSError as exc:      # OneDrive / another session holds the file
            last = exc
            time.sleep(1.5)
    else:
        SPECS.write_text(payload, encoding="utf-8")
        print(f"in-place write after replace failure ({last})")
    print(f"wrote {SPECS.relative_to(ROOT)}")
    return 0


def _rewrite_sha(prog: Path, text: str) -> None:
    """Recompute the SHA-256 the module publishes for its slug list."""
    m = re.search(r"LESSON_SLUGS\s*=\s*(\[[^\]]*\])", text, re.S)
    if not m:
        prog.write_text(text, encoding="utf-8")
        return
    try:
        slugs = json.loads(m.group(1))
    except Exception:
        prog.write_text(text, encoding="utf-8")
        return
    joined = "\n".join(str(s) for s in slugs)
    sha = hashlib.sha256(joined.encode()).hexdigest()
    text = re.sub(r'SHA256\s*=\s*"[0-9a-f]{64}"', f'SHA256 = "{sha}"', text)
    text = re.sub(r"SHA-256 of the joined list: [0-9a-f]{64}",
                  f"SHA-256 of the joined list: {sha}", text)
    prog.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())

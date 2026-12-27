# -*- coding: utf-8 -*-
"""Seed Hassan's 500d20 list into canon + manifest, merge-safe for concurrent sessions.

Rules:
  * anchor rows (first 550) never change
  * existing rows are never rewritten — rows already owned by an earlier list stay theirs
  * new rows keep canonical order, get the next free `num`, list_id="500d20"
  * canon append is idempotent and re-checked after writing (other sessions also edit it)
  * manifest write is atomic; re-read + retry if a concurrent writer overwrote our rows

Usage: python scripts/seed_w2_500d20.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS_JSON = ROOT / "brain" / "data" / "empire_batch_500d20_specs.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
CANON_FILE = ROOT / "brain" / "programme_canon.py"
REPORT = ROOT / "brain" / "data" / "empire_batch_500d20_seed_report.json"
LIST_ID = "500d20"
ANCHOR_COUNT = 550

CANON_BLOCK = '''
    try:  # Hassan's list #500d20 (500 rows, pasted 2026-12-19) — agent/skills/MCP/tooling
        from brain.programme_lesson_500d20 import LESSON_SLUGS as _L500D20
        seen = {s.lower() for s in slugs}
        for s in _L500D20:
            if s.lower() not in seen:
                seen.add(s.lower())
                slugs.append(s)
    except Exception as exc:  # additive only; the earlier programme must still stand
        _LOGGER.error("lesson-500d20 list unavailable (%s); earlier programme only", exc)
'''


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _atomic_write(path: Path, rows: list) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _best_manifest() -> list:
    best: list = []
    for path in (SPECS_FILE, BAK_FILE):
        rows = _load(path, [])
        if isinstance(rows, list) and len(rows) > len(best):
            best = rows
    return best


def _merge_canon() -> bool:
    """Insert the 500d20 canon block once; verify after write (retry on race)."""
    for _ in range(6):
        text = CANON_FILE.read_text(encoding="utf-8")
        if "programme_lesson_500d20" in text:
            return True
        marker = "\n    return slugs\n"
        idx = text.rfind(marker)
        if idx < 0:
            raise SystemExit("cannot find `return slugs` in programme_canon.py")
        new_text = text[:idx] + "\n" + CANON_BLOCK + text[idx:]
        tmp = CANON_FILE.with_suffix(".py.tmp")
        tmp.write_text(new_text, encoding="utf-8")
        os.replace(tmp, CANON_FILE)
        time.sleep(0.15)
        if "programme_lesson_500d20" in CANON_FILE.read_text(encoding="utf-8"):
            return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    from brain.programme_canon_550 import SLUGS as ANCHOR

    specs = _load(SPECS_JSON, [])
    if len(specs) != 500:
        print("specs json missing/short:", len(specs))
        return 2
    specs = sorted(specs, key=lambda s: int(s["num"]))

    if not args.dry_run:
        if not _merge_canon():
            print("FAILED to merge 500d20 canon block")
            return 3
    print("canon block:", "present" if "programme_lesson_500d20" in CANON_FILE.read_text(encoding="utf-8") else "missing")

    try:
        from brain.programme_canon import canonical_slugs
        order = canonical_slugs()
    except Exception as exc:
        print("canon import failed:", exc)
        return 3
    pos = {s.lower(): i for i, s in enumerate(order)}
    missing_canon = [s["slug"] for s in specs if s["slug"].lower() not in pos]
    print("canon count:", len(order), "| our missing from canon:", len(missing_canon))

    for attempt in range(1, 7):
        manifest = _best_manifest()
        if len(manifest) < ANCHOR_COUNT:
            print("manifest missing/short:", len(manifest))
            return 2
        if [str(r.get("slug", "")).lower() for r in manifest[:ANCHOR_COUNT]] != [s.lower() for s in ANCHOR]:
            print("ANCHOR MISMATCH — refusing to write")
            return 3
        have = {str(r.get("slug", "")).lower(): r for r in manifest}
        owned = [s["slug"] for s in specs if s["slug"].lower() in have]
        new = [s for s in specs if s["slug"].lower() not in have]
        new.sort(key=lambda s: pos.get(s["slug"].lower(), 10 ** 9))
        next_num = max([int(r.get("num", 0) or 0) for r in manifest] or [0]) + 1
        rows = []
        for s in new:
            slug = s["slug"]
            lic = s.get("license") or "unverified"
            if lic in ("NOT-FOUND", "RATE-LIMITED", ""):
                lic = "unverified"
            rows.append({
                "slug": slug, "name": s["name"], "license": lic,
                "domain": s["domain"], "summary": s["summary"], "extra_ops": [],
                "license_verified": bool(s.get("license_verified", False)),
                "license_detail": s.get("license_detail", ""),
                "link_status": s.get("link_status", "ok"),
                "user_num": s["num"], "list_id": LIST_ID,
                "source": "user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)",
                "flag": "",
                "url": s.get("url", "https://github.com/" + slug),
                "stars": s.get("stars", 0), "language": s.get("language", ""),
                "size_kb": s.get("size_kb", 0), "default_branch": s.get("default_branch", ""),
                "pushed_at": s.get("pushed_at", ""), "archived": bool(s.get("archived", False)),
                "w2": True,
            })
        for r in rows:
            r["num"] = next_num
            next_num += 1
        merged = list(manifest) + rows
        if args.dry_run:
            print("dry-run: manifest %d -> %d (new %d, owned earlier %d)" % (
                len(manifest), len(merged), len(rows), len(owned)))
            return 0
        _atomic_write(SPECS_FILE, merged)
        time.sleep(0.2)
        after = _best_manifest()
        after_slugs = {str(r.get("slug", "")).lower() for r in after}
        lost = [r["slug"] for r in rows if r["slug"].lower() not in after_slugs]
        print("attempt %d: manifest %d -> %d (new %d, owned earlier %d, lost %d)" % (
            attempt, len(manifest), len(after), len(rows), len(owned), len(lost)))
        if not lost:
            report = {
                "list": LIST_ID, "rows": 500, "new_seeded": len(rows),
                "owned_earlier": len(owned), "owned_slugs": owned,
                "seeded_slugs": [r["slug"] for r in rows],
                "canon_missing": missing_canon,
                "manifest_size": len(after), "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
            }
            REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
            return 0
        time.sleep(0.4)
    print("FAILED after retries: concurrent writes kept removing rows")
    return 4


if __name__ == "__main__":
    raise SystemExit(main())

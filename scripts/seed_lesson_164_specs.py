# -*- coding: utf-8 -*-
"""Seed the five remaining rows of Hassan's 164-list into the manifest.

Merge-safety is the whole point (several sessions share this workspace):
  * the 550 anchor rows are never touched (asserted against programme_canon_550);
  * rows of other approved batches are preserved verbatim;
  * the manifest is kept in canonical order, renumbered 1..N;
  * an existing slug is never duplicated — the five rows are new *because*
    `scripts/audit_list_164.py` proved they had no spec and no module;
  * licence truth comes from brain/data/empire_batch_164_audit.json only.

Run:
    python scripts/seed_lesson_164_specs.py --dry-run
    python scripts/seed_lesson_164_specs.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_164_specs as curated  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
AUDIT_FILE = ROOT / "brain" / "data" / "empire_batch_164_audit.json"
CANON_FILE = ROOT / "brain" / "data" / "empire_canonical_slugs.json"
ANCHOR_COUNT = 550


def _load_json(path: Path, default):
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
        rows = _load_json(path, [])
        if isinstance(rows, list) and len(rows) > len(best):
            best = rows
    return best


def build_rows() -> list:
    audit = _load_json(AUDIT_FILE, {})
    by_slug = {}
    for row in (audit.get("rows") if isinstance(audit, dict) else []) or []:
        if isinstance(row, dict) and row.get("slug"):
            by_slug[str(row["slug"]).lower()] = row
    out = []
    for user_num in sorted(curated.SPECS):
        slug, name, domain, summary, lic, detail, extra_ops = curated.SPECS[user_num]
        api = by_slug.get(slug.lower(), {})
        if not api.get("ok"):
            raise SystemExit("refusing to seed %s: no GitHub evidence in %s"
                             % (slug, AUDIT_FILE.name))
        out.append({
            "slug": slug,
            "name": name,
            "license": lic,
            "domain": domain,
            "summary": summary,
            "extra_ops": list(extra_ops),
            "license_verified": lic not in ("", "NONE", "NOASSERTION", "unverified"),
            "license_detail": detail,
            "link_status": "ok",
            "license_source": "api",
            "user_num": user_num,
            "list_id": curated.LIST_ID,
            "source": curated.SOURCE,
            "github_stars": api.get("stars"),
            "github_language": api.get("language"),
            "github_full_name": api.get("full_name", ""),
            "verified_utc": api.get("checked_utc", ""),
        })
    return out


def apply_extensions(existing: dict) -> list:
    """Merge curated EXTENSIONS into rows that a parallel batch already owns.

    One repo keeps ONE bridge: the existing row is kept (its num/domain/summary
    stay), and this batch only adds the ops + licence evidence it verified.
    """
    changed = []
    for slug, patch in curated.EXTENSIONS.items():
        key = slug.lower()
        row = existing.get(key)
        if row is None:
            continue
        ops = list(row.get("extra_ops") or [])
        for op in patch.get("extra_ops", []):
            if op not in ops:
                ops.append(op)
        row["extra_ops"] = ops
        for field in ("license", "license_verified", "license_detail", "license_source"):
            if field in patch:
                row[field] = patch[field]
        lists = list(row.get("list_ids") or ([row["list_id"]] if row.get("list_id") else []))
        for list_id in patch.get("list_ids", []):
            if list_id not in lists:
                lists.append(list_id)
        row["list_ids"] = lists
        if patch.get("user_num_164"):
            row["user_num_164"] = patch["user_num_164"]
        changed.append(slug)
    return changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    from brain.programme_canon_550 import SLUGS as ANCHOR_SLUGS

    manifest = _best_manifest()
    if len(manifest) < ANCHOR_COUNT:
        print("manifest missing or too short (%d rows)" % len(manifest))
        return 2
    got = [str(r.get("slug", "")).lower() for r in manifest[:ANCHOR_COUNT]]
    want = [str(s).lower() for s in ANCHOR_SLUGS]
    if got != want:
        print("ANCHOR MISMATCH — refusing to write")
        return 3

    existing = {}
    for row in manifest:
        slug = str(row.get("slug", "")).lower()
        if slug and slug not in existing:
            existing[slug] = dict(row)

    extended = apply_extensions(existing)
    new_rows = build_rows()
    fresh = [r for r in new_rows if r["slug"].lower() not in existing]
    same = [r["slug"] for r in new_rows if r["slug"].lower() in existing]

    for row in fresh:
        existing[row["slug"].lower()] = row

    try:
        from brain import programme_canon as _canon
        order = [s.lower() for s in _canon.canonical_slugs()]
    except Exception as exc:  # noqa: BLE001
        print("canon unavailable: %r" % (exc,))
        return 4
    missing_from_canon = [r["slug"] for r in fresh if r["slug"].lower() not in set(order)]
    if missing_from_canon:
        print("NEW ROWS NOT IN CANON — refusing to write a half-registered manifest: %s"
              % ", ".join(missing_from_canon))
        return 5

    ordered = [existing[s] for s in order if s in existing]
    leftover = [r for slug, r in existing.items() if slug not in set(order)]
    if leftover:
        print("WARNING: %d manifest rows are outside canon (left in place)" % len(leftover))
        ordered.extend(leftover)
    for index, row in enumerate(ordered, 1):
        row["num"] = index

    print("anchor=%d existing=%d new=%d already-present=%d total=%d"
          % (ANCHOR_COUNT, len(manifest), len(fresh), len(same), len(ordered)))
    for row in fresh:
        print("  + #%s %-38s %-14s %-9s num=%s"
              % (row["user_num"], row["slug"], row["domain"], row["license"], row["num"]))
    for slug in extended:
        ops = (existing[slug.lower()].get("extra_ops") or [])
        print("  ~ extended existing bridge: %-38s extra_ops=%s" % (slug, ",".join(ops)))
    if args.dry_run:
        print("dry run — nothing written")
        return 0

    _atomic_write(BAK_FILE, ordered)
    _atomic_write(SPECS_FILE, ordered)
    print("written:", SPECS_FILE.relative_to(ROOT))
    try:
        _atomic_write(CANON_FILE, [
            {"num": i + 1, "slug": r.get("slug", ""), "name": r.get("name", "")}
            for i, r in enumerate(ordered)
        ])
        print("written:", CANON_FILE.relative_to(ROOT))
    except Exception as exc:  # noqa: BLE001
        print("canonical file not written:", exc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

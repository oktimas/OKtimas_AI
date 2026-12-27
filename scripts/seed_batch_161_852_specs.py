"""Seed the manifest with Hassan's third list (#161-#852), wave by wave.

Merge-safety is the whole point, because several sessions share this workspace:
  * the 550 anchor rows are never touched (asserted against programme_canon_550);
  * rows that belong to other approved batches are preserved verbatim;
  * wave rows are appended in canonical order, so the manifest and
    programme_canon tell the same story;
  * licence truth comes from brain/data/empire_batch_161_852_audit.json — a repo
    with no licence stays `unverified`, never guessed.

Run:
    python scripts/seed_batch_161_852_specs.py --dry-run
    python scripts/seed_batch_161_852_specs.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import batch_specs_161_852 as specs  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
AUDIT_FILE = ROOT / "brain" / "data" / "empire_batch_161_852_audit.json"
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


def _audit_lookup() -> dict:
    rows = _load_json(AUDIT_FILE, [])
    if not isinstance(rows, list):
        return {}
    return {str(r.get("slug", "")).lower(): r for r in rows if isinstance(r, dict)}


def _best_manifest() -> list:
    best: list = []
    for path in (SPECS_FILE, BAK_FILE):
        rows = _load_json(path, [])
        if isinstance(rows, list) and len(rows) > len(best):
            best = rows
    return best


def build_rows(audit: dict) -> list:
    """Turn the curated wave table into manifest rows (licence from the audit).

    A slug that an EARLIER batch already bridges is skipped here: the canon list
    drops it (one repo, one bridge), so seeding it anyway would put a row in the
    manifest that canon does not know about — an invisible row that then has no
    module and no tool.  That is exactly the drift this guard prevents.
    """
    from brain import user_batch_161_852 as ub
    try:
        from brain.batch_duplicates_221_860 import DUPLICATE_SET
    except Exception:
        DUPLICATE_SET = frozenset()

    by_num = ub.by_num()
    rows, skipped = [], []
    for num in sorted(specs.BATCH_SPECS):
        name, domain, summary, extra_ops = specs.BATCH_SPECS[num]
        user_row = by_num.get(num)
        if not user_row:
            continue                     # never invent a repo
        if user_row["slug_lower"] in DUPLICATE_SET:
            skipped.append(user_row["slug"])
            continue                     # already bridged by an earlier batch
        api = (audit.get(user_row["slug_lower"], {}) or {}).get("api", {}) or {}
        license_spdx = str(api.get("license_spdx") or "unverified")
        rows.append({
            "slug": user_row["slug"],
            "name": name,
            "license": license_spdx,
            "domain": domain,
            "summary": summary,
            "extra_ops": list(extra_ops),
            "license_verified": license_spdx not in ("", "NONE", "NOASSERTION", "unverified"),
            "license_detail": str(api.get("license_name") or ""),
            "link_status": "ok" if api.get("ok") else "unchecked",
            "user_num": num,
            # The SAME number means a different repo in each user list (#221 is
            # Starship in the 221-860 batch and VoltAgent here), so every row
            # names its list. Without this the manifest cannot tell them apart.
            "list_id": "161_852",
            "source": "user list 161-852 (2026-12-06)",
        })
    if skipped:
        print("skipped (already bridged by an earlier batch): %s" % ", ".join(skipped))
    return rows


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

    audit = _audit_lookup()
    new_rows = build_rows(audit)
    if not new_rows:
        print("no curated rows — fill brain/specs_161_852.BATCH_SPECS first")
        return 4

    existing = {}
    for row in manifest:
        slug = str(row.get("slug", "")).lower()
        if slug and slug not in existing:
            existing[slug] = row
    # never duplicate: drop a curated row whose slug is already in the manifest
    fresh = [row for row in new_rows if str(row["slug"]).lower() not in existing]
    same = [row for row in new_rows if str(row["slug"]).lower() in existing]

    rows = [dict(r) for r in manifest]
    # Keep the manifest in CANONICAL order, not append order.  Other approved
    # lists (the lesson-547 batch) are appended to canon by a parallel session,
    # so appending our rows at the end would put them BEFORE that list and break
    # the "manifest follows canonical order" invariant.
    existing_by_slug = {str(r.get("slug", "")).lower(): r for r in rows}
    for offset, row in enumerate(fresh, 1):
        row["num"] = len(rows) + offset
        existing_by_slug[str(row["slug"]).lower()] = dict(row)

    try:
        from brain import programme_canon as _canon
        order = [s.lower() for s in _canon.canonical_slugs()]
    except Exception:
        order = []
    if order:
        ordered = [existing_by_slug[s] for s in order if s in existing_by_slug]
        leftovers = [r for slug, r in existing_by_slug.items() if slug not in set(order)]
        ordered.extend(leftovers)
    else:
        ordered = list(existing_by_slug.values())
    rows = ordered
    for index, row in enumerate(rows, 1):
        row["num"] = index

    verified = sum(1 for r in fresh if r.get("license_verified"))
    print("anchor=%d existing=%d new=%d already-present=%d total=%d"
          % (ANCHOR_COUNT, len(manifest), len(fresh), len(same), len(rows)))
    print("new rows licence-verified: %d/%d" % (verified, len(fresh)))
    for row in fresh[:5]:
        print("  + #%s %-40s %-22s %s" % (row["num"], row["slug"], row["domain"], row["license"]))

    if args.dry_run:
        print("dry run — nothing written")
        return 0

    _atomic_write(BAK_FILE, rows)
    _atomic_write(SPECS_FILE, rows)
    print("written:", SPECS_FILE)

    # canonical slug file keeps the agent ledger in step with the manifest
    try:
        _atomic_write(CANON_FILE, [
            {"num": i + 1, "slug": r.get("slug", ""), "name": r.get("name", "")}
            for i, r in enumerate(rows)
        ])
        print("written:", CANON_FILE)
    except Exception as exc:  # noqa: BLE001
        print("canonical file not written:", exc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

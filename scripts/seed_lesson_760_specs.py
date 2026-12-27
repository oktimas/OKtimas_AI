import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_760_specs as curated
from brain import user_batch_760 as ub

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
EVIDENCE_FILE = ROOT / "brain" / "data" / "empire_lesson_760_repos.json"
ANCHOR_COUNT = 550


def _load(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _best_manifest():
    best = []
    for path in (SPECS_FILE, BAK_FILE):
        rows = _load(path, [])
        if isinstance(rows, list) and len(rows) > len(best):
            best = rows
    return best


def _atomic_write(path, rows):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _evidence():
    rows = _load(EVIDENCE_FILE, [])
    if not isinstance(rows, list):
        return {}
    return {str(r.get("slug", "")).lower(): r for r in rows if isinstance(r, dict)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    from brain.programme_canon import canonical_slugs
    from brain.programme_canon_550 import SLUGS as ANCHOR

    manifest = _best_manifest()
    if len(manifest) < ANCHOR_COUNT:
        print("manifest missing or too short (%d rows)" % len(manifest))
        return 2
    got = [str(r.get("slug", "")).lower() for r in manifest[:ANCHOR_COUNT]]
    if got != [s.lower() for s in ANCHOR]:
        print("ANCHOR MISMATCH — refusing to write")
        return 3

    order = canonical_slugs()
    have = {str(r.get("slug", "")).lower(): r for r in manifest}
    ev = _evidence()
    ub_rows = ub.by_slug()
    next_num = len(manifest) + 1
    added = 0
    missing_curation = []
    for slug in order:
        if slug.lower() in have:
            continue
        row = ub_rows.get(slug.lower())
        spec = curated.SPECS.get(slug) if slug in curated.SPECS else None
        # also try case-insensitive
        if spec is None:
            for k, v in curated.SPECS.items():
                if k.lower() == slug.lower():
                    spec = v
                    break
        if row is None or spec is None:
            # only care about 760-list slugs
            if row is not None:
                missing_curation.append(slug)
            continue
        licrow = ev.get(slug.lower(), {})
        license_val = licrow.get("license", "unverified")
        if license_val in (None, ""):
            license_val = "unverified"
        have[slug.lower()] = {
            "slug": row["slug"],
            "name": row["name"],
            "license": license_val,
            "domain": spec[0],
            "summary": spec[1],
            "extra_ops": [],
            "license_verified": False,
            "license_detail": licrow.get("license_name", ""),
            "link_status": "ok" if licrow.get("status") == "ok" else licrow.get("status", "unchecked"),
            "user_num": row["num"],
            "list_id": ub.LIST_ID,
            "source": row["source"],
            "num": next_num,
        }
        next_num += 1
        added += 1

    rows = [have[s.lower()] for s in order if s.lower() in have]
    if missing_curation:
        print("NOT SEEDED (no curated spec): %d" % len(missing_curation))
        for slug in missing_curation[:20]:
            print("  " + slug)
        return 4
    if [str(r.get("slug", "")).lower() for r in rows] != [s.lower() for s in order]:
        print("ORDER MISMATCH after merge — refusing to write")
        return 5
    print("manifest rows: %d -> %d (added %d)" % (len(manifest), len(rows), added))
    if args.dry_run:
        return 0
    _atomic_write(SPECS_FILE, rows)
    print("wrote %s" % SPECS_FILE.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
PY
"""Seed the 3 verified-new repos from 650p + 650v11 into the manifest.

Two lists, two files, one index space each; this script handles both so the
numbers stay exact.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from brain import specs_650p_650v11_tail as specs  # noqa: E402
from seed_batch_specs import parse_list  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
CANON_FILE = ROOT / "brain" / "data" / "empire_canonical_slugs.json"

JOBS = (
    ("650p", "brain/data/empire_user_list_650p.txt", specs.BATCH_SPECS_650P,
     "brain/data/empire_user_list_650p_audit.json"),
    ("650v11", "brain/data/empire_user_list_650v11.txt", specs.BATCH_SPECS_650V11,
     "brain/data/empire_user_list_650v11_audit.json"),
)


def load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def main() -> int:
    manifest = load(SPECS_FILE, []) or load(BAK_FILE, [])
    if not manifest:
        print("manifest missing")
        return 2
    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest}
    added = 0
    for list_id, list_path, batch, audit_path in JOBS:
        by_num = parse_list(ROOT / list_path)
        audit = {}
        for row in load(ROOT / audit_path, []) or []:
            if isinstance(row, dict) and row.get("slug"):
                audit[str(row["slug"]).lower()] = row
        for num in sorted(batch):
            name, domain, summary, extra = batch[num]
            slug = by_num.get(num)
            if not slug:
                continue
            api = (audit.get(slug.lower(), {}) or {}).get("api", {}) or {}
            if not api.get("ok"):
                continue
            if slug.lower() in by_slug:
                continue
            licence = str(api.get("license_spdx") or "unverified")
            by_slug[slug.lower()] = {
                "slug": slug, "name": name, "license": licence, "domain": domain,
                "summary": summary, "extra_ops": list(extra),
                "license_verified": licence not in ("", "NONE", "NOASSERTION", "unverified"),
                "license_detail": str(api.get("license_name") or ""),
                "link_status": "ok", "user_num": num, "list_id": list_id,
                "source": "curated batch %s" % list_id,
            }
            added += 1
            print("  + %-40s %-16s %s" % (slug, domain, licence))

    if not added:
        print("nothing new to add")
        return 0
    try:
        from brain import programme_canon as canon
        order = [s.lower() for s in canon.canonical_slugs()]
    except Exception:
        order = []
    if order:
        out = [by_slug[s] for s in order if s in by_slug]
        out += [r for s, r in by_slug.items() if s not in set(order)]
    else:
        out = list(by_slug.values())
    for i, row in enumerate(out, 1):
        row["num"] = i
    for path in (BAK_FILE, SPECS_FILE):
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
    CANON_FILE.write_text(json.dumps(
        [{"num": i + 1, "slug": r.get("slug", ""), "name": r.get("name", "")}
         for i, r in enumerate(out)], ensure_ascii=False, indent=1), encoding="utf-8")
    print("added=%d | manifest rows=%d" % (added, len(out)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

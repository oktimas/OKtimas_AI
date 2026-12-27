"""Seed the manifest with Hassan's tenth list (650e) — only verified repos.

Rules (same as every other batch seeder):
  * never invent a row: the slug must exist in the list AND be verified on GitHub
  * never duplicate: a slug already in the manifest is reused, not re-added
  * canonical order is rebuilt after appending, so the manifest == canon prefix
  * licence comes from the audit file; unknown stays `unverified`

Run:
    python scripts/seed_batch_650e_specs.py --dry-run
    python scripts/seed_batch_650e_specs.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import specs_650e as specs  # noqa: E402
from brain import user_batch_650e as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
CANON_FILE = ROOT / "brain" / "data" / "empire_canonical_slugs.json"
LIST_ID = "650e"


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _atomic(path: Path, rows: list) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def build_rows() -> list:
    by_num = ub.by_num()
    audit = ub.audit()
    out = []
    for num in sorted(specs.BATCH_SPECS):
        name, domain, summary, extra_ops = specs.BATCH_SPECS[num]
        user_row = by_num.get(num)
        if not user_row:
            continue
        api = (audit.get(user_row["slug_lower"], {}) or {}).get("api", {}) or {}
        if not api.get("ok"):
            continue                      # never seed a repo that does not exist
        licence = str(api.get("license_spdx") or "unverified")
        out.append({
            "slug": user_row["slug"], "name": name,
            "license": licence, "domain": domain, "summary": summary,
            "extra_ops": list(extra_ops),
            "license_verified": licence not in ("", "NONE", "NOASSERTION", "unverified"),
            "license_detail": str(api.get("license_name") or ""),
            "link_status": "ok", "user_num": num,
            "list_id": LIST_ID,
            "source": "user list 650e (2026-12-10, verified on GitHub)",
        })
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    manifest = _load(SPECS_FILE, []) or _load(BAK_FILE, [])
    if not manifest:
        print("manifest missing")
        return 2

    rows = build_rows()
    have = {str(r.get("slug", "")).lower() for r in manifest}
    fresh = [r for r in rows if str(r["slug"]).lower() not in have]
    print("curated=%d verified=%d new=%d already-present=%d"
          % (len(specs.BATCH_SPECS), len(rows), len(fresh), len(rows) - len(fresh)))
    for r in fresh:
        print("  + %-42s %-18s %s" % (r["slug"], r["domain"], r["license"]))
    if args.dry_run:
        print("dry run — nothing written")
        return 0

    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest}
    for r in fresh:
        by_slug[str(r["slug"]).lower()] = dict(r)

    # rebuild in canonical order so the manifest stays canon-ordered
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

    _atomic(BAK_FILE, out)
    _atomic(SPECS_FILE, out)
    _atomic(CANON_FILE, [{"num": i + 1, "slug": r.get("slug", ""), "name": r.get("name", "")}
                         for i, r in enumerate(out)])
    print("written:", SPECS_FILE, "rows:", len(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

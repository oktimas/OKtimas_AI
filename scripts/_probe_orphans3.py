# -*- coding: utf-8 -*-
"""Probe 3: find which manifest rows should own the remaining orphan ops."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    from brain import empire_repos as er
    from brain import user_batch_905, user_batch_948, user_batch_sec1000
    from brain import lesson_168_specs, lesson_sec1000_specs

    rows = er.specs()
    by_slug = {str(r.get("slug", "")).lower(): r for r in rows}

    # 1) c2-framework candidates from sec1000 specs #501-505
    print("c2-framework candidates (sec1000 specs):")
    for num in (501, 502, 503, 504, 505):
        spec = lesson_sec1000_specs.SPECS.get(num)
        row = user_batch_sec1000.repo_rows()[num - 1] if num <= len(user_batch_sec1000.repo_rows()) else {}
        slug = row.get("slug", "")
        print("  #%s %-12s -> %-34s in_manifest=%s domain=%s" % (
            num, spec[0] if spec else "?", slug,
            slug.lower() in by_slug,
            by_slug.get(slug.lower(), {}).get("domain", "-")))

    # 2) 168 browser candidates
    print("\n168 browser candidates:")
    for num in range(35, 42):
        row = None
        try:
            from brain import user_batch_168
            row = user_batch_168.repo_rows()[num - 1]
        except Exception as exc:  # noqa: BLE001
            print("   (no user_batch_168: %s)" % exc)
            break
        slug = row.get("slug", "")
        m = by_slug.get(slug.lower())
        print("  #%s %-34s in_manifest=%s domain=%s extra_ops=%s" % (
            num, slug, bool(m), (m or {}).get("domain", "-"),
            (m or {}).get("extra_ops", "-")))

    # 3) 905 rows: sections mentioning array/storage; 948 rows: property/real-estate
    print("\n905 sections with array/storage:")
    seen = set()
    for r in user_batch_905.repo_rows():
        sec = str(r.get("section", ""))
        if any(k in sec.lower() for k in ("array", "storage", "columnar", "hdf")):
            if sec not in seen:
                seen.add(sec)
                print("  section: %s | sample slug: %s | domain=%s" % (sec, r["slug"], r.get("domain")))
    print("\n948 sections with property/real-estate:")
    seen = set()
    for r in user_batch_948.repo_rows():
        sec = str(r.get("section", ""))
        if any(k in sec.lower() for k in ("prop", "real estate", "rent", "rental")):
            if sec not in seen:
                seen.add(sec)
                print("  section: %s | sample slug: %s | domain=%s" % (sec, r["slug"], r.get("domain")))

    # 4) rows in manifest with domains closest
    for d in ("datasets", "data-platform", "geo-spatial", "dataframe", "database-research"):
        n = sum(1 for r in rows if r.get("domain") == d)
        print("  domain %-18s rows=%d" % (d, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())

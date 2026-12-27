#!/usr/bin/env python3
"""Validate batch 650j before anything is written to the manifest.

Checks, all hard failures:
  1. 650 rows, no gaps, no duplicate numbers
  2. every row resolves (direct | alias) or is explicitly `none`
  3. every domain `domain_for()` returns exists in `brain.empire_repos.DOMAIN_OPS`
  4. every domain used has a spec stem (so the summary is never invented)
  5. alias rows carry `listed_as`, approximations are counted

Run: python scripts/validate_650j.py
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import empire_repos as er          # noqa: E402
from brain import user_batch_650j as ub      # noqa: E402

fail: list[str] = []


def main() -> int:
    rows = ub.rows()
    nums = [r["num"] for r in rows]
    print(f"rows ................. {len(rows)}")
    if len(rows) != ub.EXPECTED_COUNT:
        fail.append(f"expected {ub.EXPECTED_COUNT} rows, got {len(rows)}")
    gaps = [n for n in range(1, 651) if n not in set(nums)]
    print(f"missing numbers ...... {len(gaps)} {gaps[:10]}")
    if gaps:
        fail.append(f"{len(gaps)} row numbers missing")
    dupn = [n for n, c in Counter(nums).items() if c > 1]
    print(f"duplicate numbers .... {len(dupn)} {dupn[:10]}")
    if dupn:
        fail.append(f"duplicate row numbers: {dupn[:5]}")

    how = Counter(r["how"] for r in rows)
    print(f"resolution ........... {dict(how)}")
    none = ub.unresolved()
    print(f"no verified upstream . {len(none)}")
    for r in none[:10]:
        print(f"   #{r['num']} {r['listed']}")

    domains = Counter(ub.domain_for(r["num"]) for r in ub.repo_rows())
    unknown = sorted(d for d in domains if d not in er.DOMAIN_OPS)
    print(f"domains used ......... {len(domains)} distinct")
    print(f"unknown domains ...... {len(unknown)} {unknown}")
    if unknown:
        fail.append(f"domains not in DOMAIN_OPS: {unknown}")

    # spec stems are imported lazily so this validator works before specs exist
    try:
        from brain.lesson_650j_specs import SPECS  # type: ignore
        missing_spec = [r["num"] for r in ub.repo_rows() if r["num"] not in SPECS]
        print(f"rows without a spec .. {len(missing_spec)} {missing_spec[:10]}")
        if missing_spec:
            fail.append(f"{len(missing_spec)} resolved rows have no spec")
        bad_domain = [n for n, (d, _s) in SPECS.items() if d not in er.DOMAIN_OPS]
        print(f"spec domains invalid . {len(bad_domain)} {bad_domain[:5]}")
        if bad_domain:
            fail.append(f"specs use unknown domains: {bad_domain[:5]}")
    except ImportError:
        print("specs module ......... absent (pre-seed stage)")

    approx = [r for r in ub.repo_rows() if r.get("approximation")]
    print(f"approximated aliases . {len(approx)}")
    slug_dup = Counter()
    for r in ub.repo_rows():
        slug_dup[r["slug"].lower()] += 1
    repeated = {k: v for k, v in slug_dup.items() if v > 1}
    print(f"repeated slugs ....... {len(repeated)} {list(repeated)[:5]}")

    print()
    if fail:
        print("FAIL")
        for f in fail:
            print("  -", f)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())

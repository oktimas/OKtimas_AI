# -*- coding: utf-8 -*-
"""Find orphan ops: ops in OP_IMPL that no manifest spec row can ever reach.

An op is "orphan" when no row's domain/extra_ops can resolve to it.  The empire
gate fails on these ("no implementing spec satisfies the invariant") because the
invariant harness picks a spec row and calls the op — with no owning row there
is nothing to call.

Output: brain/data/orphan_ops_2026-12-19.json
    {"orphans": {op: {"domains": [...], "rows_in_domains": N}},
     "fixable_by_row": [...], "dead_ops": [...], "counts": {...}}

Read-only.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    from brain import empire_repos as er
    rows = er.specs()
    ops_by_domain = er.DOMAIN_OPS
    # domain -> how many rows use it
    rows_by_domain = defaultdict(int)
    for row in rows:
        rows_by_domain[str(row.get("domain") or "general")] += 1

    reachable = set()
    for row in rows:
        for op in er.ops_of(row):
            reachable.add(op)

    orphans = {}
    for op in sorted(er.OP_IMPL):
        if op in reachable:
            continue
        domains = sorted(d for d, ops in ops_by_domain.items() if op in ops)
        orphans[op] = {
            "domains": domains,
            "rows_in_domains": {d: rows_by_domain.get(d, 0) for d in domains},
            "impl": er.OP_IMPL.get(op, ""),
        }

    # Option A: a domain exists (or can exist) with zero rows -> add rows
    # Option B: op is in no domain's op list at all -> truly dead op entry
    dead_ops = []
    for op, info in orphans.items():
        if not info["domains"]:
            dead_ops.append(op)

    # group by domain for reporting
    by_domain = defaultdict(list)
    for op, info in orphans.items():
        for d in (info["domains"] or ["<no-domain>"]):
            by_domain[d].append(op)

    payload = {
        "orphans": orphans,
        "dead_ops": dead_ops,
        "by_domain": {d: sorted(v) for d, v in by_domain.items()},
        "counts": {
            "specs": len(rows),
            "op_impl": len(er.OP_IMPL),
            "reachable_ops": len(reachable),
            "orphan_ops": len(orphans),
            "dead_ops_no_domain": len(dead_ops),
            "domains": {d: {"rows": rows_by_domain.get(d, 0), "ops": len(ops_by_domain.get(d, []))}
                        for d in sorted(set(list(by_domain) + list(rows_by_domain)))},
        },
    }
    out = ROOT / "brain" / "data" / "orphan_ops_2026-12-19.json"
    out.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print("specs=%d op_impl=%d reachable=%d orphans=%d dead_no_domain=%d"
          % (len(rows), len(er.OP_IMPL), len(reachable), len(orphans), len(dead_ops)))
    print("\nby domain:")
    for d in sorted(by_domain):
        print("  %-28s orphan_ops=%-3d rows_in_domain=%s" % (
            d, len(by_domain[d]), rows_by_domain.get(d, 0)))
    if dead_ops:
        print("\ndead ops (in OP_IMPL, in no domain's op list):")
        print("  " + ", ".join(dead_ops[:40]))
    print("\njson ->", out.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())

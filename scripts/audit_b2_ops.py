"""Audit every programme-B2 op with real inputs (like the 550 audit).

For each active repo and each assigned op, build a plausible payload from the
op's declared params (reusing the empire sample table) and run it.

Run: python scripts/audit_b2_ops.py [--json]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from brain import empire_repos as er  # noqa: E402
from brain import programme_b2 as b2  # noqa: E402
from audit_empire_ops import payload_for  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    total = ok = 0
    failures = []
    per_domain = Counter()
    for spec in b2.active_specs():
        for op in spec["ops"]:
            total += 1
            per_domain[spec["domain"]] += 1
            out = b2.run_repo(spec["slug"], op, **payload_for(op))
            if out.get("ok"):
                ok += 1
            else:
                failures.append({"num": spec["num"], "slug": spec["slug"], "op": op,
                                 "error": out.get("error")})
    summary = {"repos": len(b2.active_specs()), "ops_run": total, "ok": ok,
               "failed": total - ok, "pass_pct": round(100 * ok / max(1, total), 2),
               "by_domain": dict(sorted(per_domain.items()))}
    if args.json:
        print(json.dumps({"summary": summary, "failures": failures}, indent=1))
    else:
        print(json.dumps(summary, indent=1))
        for f in failures[:20]:
            print("FAIL %-45s %-14s %s" % (f["slug"][:45], f["op"], f["error"]))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""Verify the 2026-12-20 orphan-op fix (reachable + no dead ops)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    from brain import empire_repos as er
    rows = er.specs()
    reachable = set()
    for row in rows:
        reachable.update(er.ops_of(row))
    orphans = sorted(op for op in er.OP_IMPL if op not in reachable)
    print("specs=%d op_impl=%d reachable=%d orphans=%d" % (
        len(rows), len(er.OP_IMPL), len(reachable), len(orphans)))
    if orphans:
        print("ORPHANS:", ", ".join(orphans))
    by_slug = {str(r.get("slug", "")).lower(): r for r in rows}
    for slug in ("hdfgroup/hdf5", "bc-security/empire", "its-a-feature/mythic",
                 "browser-use/browser-use", "browserbase/stagehand"):
        row = by_slug.get(slug)
        print("  %-28s row=%s ops=%s" % (slug, bool(row),
                                         er.ops_of(row) if row else "-"))
    print("DOMAIN browser-automation:", er.DOMAIN_OPS.get("browser-automation"))
    print("DOMAIN post-training-rl:", er.DOMAIN_OPS.get("post-training-rl"))
    print("proptech in DOMAIN_OPS:", "proptech" in er.DOMAIN_OPS)
    print("demo hdf5:", er.run_op(by_slug["hdfgroup/hdf5"], "demo").get("ok"))
    print("run array_plan via hdf5:", er.run_op(by_slug["hdfgroup/hdf5"], "array_plan",
                                                goal="store arrays").get("ok"))
    print("run browser_plan via browser-use:",
          er.run_op(by_slug["browser-use/browser-use"], "browser_plan",
                    goal="test checkout").get("ok"))
    print("run grpo via a post-training-rl row:",
          er.run_op(next(r for r in rows if r.get("domain") == "post-training-rl") if any(
              r.get("domain") == "post-training-rl" for r in rows) else {},
              "grpo", rewards=[1.0, 0.5]).get("ok"))
    return 0 if not orphans else 1


if __name__ == "__main__":
    sys.exit(main())

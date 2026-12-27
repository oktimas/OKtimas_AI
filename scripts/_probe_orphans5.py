# -*- coding: utf-8 -*-
"""Probe 5: test expectations + where ops are defined."""
from __future__ import annotations

import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    # import is slow on first run; keep output compact
    from brain import empire_repos as er
    for op in ("property_plan", "listing_check", "rent_budget", "browser_plan",
               "browser_budget", "grpo", "array_plan", "chunk_check",
               "c2_opsec_plan"):
        doms = [d for d, ops in er.DOMAIN_OPS.items() if op in ops]
        print("OP %-18s domains=%-28s impl=%s params=%s" % (
            op, ",".join(doms) or "-", er.OP_IMPL.get(op), er.OP_PARAMS.get(op)))
    print()
    # tests mentioning the domains/ops
    for p in sorted((ROOT / "tests").glob("test_empire*.py")):
        t = p.read_text(encoding="utf-8", errors="replace")
        marks = []
        for key in ("proptech", "array-storage", "c2-framework", "browser-automation",
                    "listing_check", "rent_budget", "array_plan", "chunk_check",
                    "browser_plan", "browser_budget", "grpo"):
            if key in t:
                marks.append(key)
        if marks:
            print("%-38s %s" % (p.name, ",".join(marks)))
    # proptech block in 948 domains module
    t = (ROOT / "brain" / "empire_domains_lesson_948.py").read_text(encoding="utf-8")
    i = t.find('"proptech"')
    if i >= 0:
        print("\n948 proptech block:\n", t[i - 30:i + 430])
    # how OP_IMPL built in 948 domains module
    j = t.rfind("OP_IMPL")
    print("\n948 OP_IMPL definition tail:\n", t[j:j + 400])
    return 0


if __name__ == "__main__":
    sys.exit(main())

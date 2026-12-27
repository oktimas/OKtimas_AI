# -*- coding: utf-8 -*-
"""Tiny read-only probe for the orphan ops (no full-repo scans)."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    from brain import empire_repos as er
    rows = er.specs()
    print("DOMAIN_OPS:")
    for d in ("array-storage", "c2-framework", "proptech", "browser-automation", "rl-library"):
        print("  %-22s ops=%s" % (d, er.DOMAIN_OPS.get(d)))
    lc = Counter(str(r.get("list_id", "")) for r in rows)
    print("\nlist rows:", {k: lc.get(k, 0) for k in ("905", "948", "sec1000", "168", "920", "650v11")})
    for op in ("browser_plan", "browser_budget", "grpo", "array_plan", "chunk_check",
               "c2_opsec_plan", "listing_check", "rent_budget"):
        print("  %-18s impl=%-38s callable=%s" % (op, er.OP_IMPL.get(op), bool(er.impl_for(op))))
    # Where do the orphan domains live in module files?
    for mod in ("empire_domains_lesson_168", "empire_domains_lesson_905",
                "empire_domains_lesson_sec1000", "empire_domains_lesson_948",
                "empire_domains_lesson_650v11", "domains_920"):
        p = ROOT / "brain" / (mod + ".py")
        if not p.is_file():
            print("missing module", mod)
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        for d in ("array-storage", "c2-framework", "proptech", "browser-automation"):
            if ('"%s"' % d) in txt:
                idx = txt.find(d)
                print("  %s defines %s -> %s" % (mod, d, txt[idx:idx + 160].replace("\n", " ")))
    # tests referencing these ops
    for op in ("array_plan", "chunk_check", "c2_opsec_plan", "listing_check", "rent_budget",
               "browser_plan", "browser_budget", "grpo"):
        hits = []
        for p in sorted((ROOT / "tests").glob("*.py")):
            try:
                t = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if re.search(r"\b%s\b" % re.escape(op), t):
                hits.append(p.name)
        print("  tests for %-16s -> %s" % (op, ",".join(hits[:4]) or "-"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

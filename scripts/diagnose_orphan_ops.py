# -*- coding: utf-8 -*-
"""Explain the orphan ops: which module registered them, which rows/lists exist.

Read-only diagnostic for the 11 orphan ops found by audit_orphan_ops.py.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    from brain import empire_repos as er
    rows = er.specs()

    orphan_domains = ["array-storage", "c2-framework", "proptech", "browser-automation"]
    for d in orphan_domains:
        print("DOMAIN %-22s ops=%s" % (d, er.DOMAIN_OPS.get(d)))
    print()
    for op in ("browser_plan", "browser_budget", "grpo", "array_plan", "chunk_check",
               "c2_opsec_plan", "listing_check", "rent_budget"):
        impl = er.OP_IMPL.get(op)
        params = er.OP_PARAMS.get(op)
        fn = er.impl_for(op)
        print("OP %-20s impl=%-38s params=%s callable=%s" % (
            op, impl, params, bool(fn)))

    print("\nrows whose domain contains orphan-domain names:")
    cnt = Counter(str(r.get("domain", "")) for r in rows)
    for d in orphan_domains:
        print("  %-22s rows=%d" % (d, cnt.get(d, 0)))

    print("\nlist_id counts (top 20):")
    for lid, n in Counter(str(r.get("list_id", "")) for r in rows).most_common(20):
        print("  %-10s %d" % (lid or "<none>", n))

    # Where were the orphan domains defined across brain modules?
    import re
    print("\nmodules defining orphan domains / ops:")
    for path in sorted((ROOT / "brain").glob("*.py")):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        hits = [d for d in orphan_domains if ('"%s"' % d) in text or ("'%s'" % d) in text]
        if hits:
            print("  %-56s domains=%s" % (path.name, ",".join(hits)))

    print("\nimpl modules exist:")
    for mod in ("empire_impl_lesson_905", "empire_impl_lesson_sec1000",
                "empire_impl_lesson_948", "empire_impl_lesson_168", "domain_impl"):
        p = ROOT / "brain" / (mod + ".py")
        print("  %-34s exists=%s" % (mod, p.is_file()))
    return 0


if __name__ == "__main__":
    sys.exit(main())

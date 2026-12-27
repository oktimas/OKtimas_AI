# -*- coding: utf-8 -*-
"""Find manifest rows whose `domain` is not a real DOMAIN_OPS key.

A domain that does not exist silently degrades the repo to `general` ops, which
is exactly the kind of capability loss the mission forbids.  This script reports
them (and can fix them with an explicit slug->domain map).

  python scripts/audit_domains_lesson_1000.py
  python scripts/audit_domains_lesson_1000.py --fix
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(ROOT))

SPECS = os.path.join(ROOT, "brain", "data", "empire_specs.json")

# explicit corrections: wrong -> right (only where the intent is unambiguous)
FIX_MAP = {
    "data-engineering": "data-platform",
    "data-quality": "data-validation",
    "data": "data-platform",
    "agents": "agent-sdk",
    "agent": "agent-sdk",
    "llm": "model-family",
    "rag": "rag-graph",
    "memory-os": "memory",
    "vector-db": "vector-search",
    "web": "web-framework",
    "misc": "general",
    "other": "general",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true")
    args = ap.parse_args()

    from brain import empire_repos as er

    with open(SPECS, encoding="utf-8") as fh:
        rows = json.load(fh)

    bad = [(i, r) for i, r in enumerate(rows)
           if str(r.get("domain") or "") not in er.DOMAIN_OPS]
    print("manifest rows: %d" % len(rows))
    print("rows with an unknown domain: %d" % len(bad))
    print()
    by_domain = Counter(str(r.get("domain") or "") for _, r in bad)
    for dom, n in by_domain.most_common():
        usable = FIX_MAP.get(dom, "<no fix mapped>")
        print("  %-24s %4d  -> %s" % (dom or "(empty)", n, usable))

    fixable = [(i, r) for i, r in bad if str(r.get("domain")) in FIX_MAP]
    print()
    print("fixable with the mapped correction: %d" % len(fixable))
    unfixable = [(i, r) for i, r in bad if str(r.get("domain")) not in FIX_MAP]
    if unfixable:
        print("NEEDS HUMAN DECISION: %d" % len(unfixable))
        for _, r in unfixable[:40]:
            print("  %-52s domain=%r list_id=%r"
                  % (r.get("slug"), r.get("domain"), r.get("list_id")))

    if args.fix and fixable:
        for i, r in fixable:
            rows[i]["domain"] = FIX_MAP[str(r["domain"])]
        tmp = SPECS + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(rows, fh, indent=1, ensure_ascii=False)
        os.replace(tmp, SPECS)
        print("fixed %d rows" % len(fixable))
    return 0


if __name__ == "__main__":
    sys.exit(main())

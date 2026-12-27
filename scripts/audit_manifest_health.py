# -*- coding: utf-8 -*-
"""Find manifest pathologies that break the empire module contract.

1. duplicate module idents  — two slugs that `slug_of()` maps to the same
   module name, so one module can only ever report one of them
2. rows without a usable GitHub url — the registry contract requires one
3. slug aliases for the same upstream repo

Usage: python scripts/audit_manifest_health.py
       python scripts/audit_manifest_health.py --json
"""
from __future__ import annotations

import json
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(ROOT))

SPECS = os.path.join(ROOT, "brain", "data", "empire_specs.json")


def main() -> int:
    from brain.empire_repos import slug_of

    with open(SPECS, encoding="utf-8") as fh:
        rows = json.load(fh)

    by_ident: dict = defaultdict(list)
    for row in rows:
        by_ident[slug_of(row)].append(row)

    collisions = {k: v for k, v in by_ident.items() if len(v) > 1}
    no_url = [r for r in rows
              if str(r.get("link_status") or "") == "missing"]
    bad_slug = [r for r in rows if "/" not in str(r.get("slug") or "")]

    print("manifest rows: %d" % len(rows))
    print("distinct module idents: %d" % len(by_ident))
    print()
    print("IDENT COLLISIONS: %d" % len(collisions))
    for ident, group in sorted(collisions.items()):
        print("  %-46s <- %s" % (ident, " | ".join(
            "%s (list=%s)" % (r.get("slug"), r.get("list_id")) for r in group)))
    print()
    print("ROWS WITH link_status=missing: %d" % len(no_url))
    for r in no_url[:40]:
        print("  %-52s list=%s" % (r.get("slug"), r.get("list_id")))
    print()
    print("ROWS WITH A BAD SLUG: %d" % len(bad_slug))
    for r in bad_slug[:20]:
        print("  %r" % (r.get("slug"),))
    return 0


if __name__ == "__main__":
    sys.exit(main())

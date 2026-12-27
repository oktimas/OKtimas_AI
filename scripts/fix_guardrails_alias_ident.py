# -*- coding: utf-8 -*-
"""Give the stale guardrails alias its own module ident.

`NVIDIA-NeMo/Guardrails` (list 650b, old upstream name) and
`NVIDIA/NeMo-Guardrails` (list 168/1000, current name) are the same repo, so both
normalise to the ident `nvidia_nemo_guardrails`.  One module can only report one
slug, which made a strict contract test fail for the other row.

Fix: tag the stale row with an explicit `module_ident` so each row owns its own
module (see `brain.empire_repos.slug_of`).  Non-destructive: the row stays, the
list keeps its record, both slugs become honestly callable.

    python scripts/fix_guardrails_alias_ident.py --dry-run
    python scripts/fix_guardrails_alias_ident.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

SPECS = os.path.join(ROOT, "brain", "data", "empire_specs.json")
STALE = "nvidia-nemo/guardrails"
LIVE = "nvidia/nemo-guardrails"
IDENT = "nvidia_nemo_guardrails_legacy"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    with open(SPECS, encoding="utf-8") as fh:
        rows = json.load(fh)

    by_slug = {str(r.get("slug", "")).lower(): r for r in rows}
    stale = by_slug.get(STALE)
    live = by_slug.get(LIVE)
    if stale is None:
        print("stale row %r not present — nothing to do" % STALE)
        return 0
    if live is None:
        print("live row %r not present — refusing (alias would be pointless)" % LIVE)
        return 2
    if stale.get("module_ident") == IDENT:
        print("already tagged: %s -> %s" % (stale["slug"], IDENT))
        return 0

    stale["module_ident"] = IDENT
    print("%s -> module_ident=%s (live row keeps the shared name: %s)"
          % (stale["slug"], IDENT, live["slug"]))
    if args.dry_run:
        return 0
    tmp = SPECS + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(rows, fh, indent=1, ensure_ascii=False)
    os.replace(tmp, SPECS)
    print("wrote %s" % os.path.basename(SPECS))
    return 0


if __name__ == "__main__":
    sys.exit(main())

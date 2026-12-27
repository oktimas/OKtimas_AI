# -*- coding: utf-8 -*-
"""Repair generated empire modules that drifted from their manifest spec.

Drift happens when a spec row is corrected (domain/licence/url) but its module
was generated earlier — the module then advertises ops the spec no longer
selects.  This tool finds those and regenerates the module with the canonical
template from `build_lesson_1000_integrations`.

    python scripts/repair_module_spec_drift.py            # dry run report
    python scripts/repair_module_spec_drift.py --fix
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

SPECS = os.path.join(ROOT, "brain", "data", "empire_specs.json")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true")
    args = ap.parse_args()

    from brain import empire_repos as er
    import build_lesson_1000_integrations as builder

    with open(SPECS, encoding="utf-8") as fh:
        rows = json.load(fh)

    drift = []
    for spec in rows:
        ident = er.slug_of(spec)
        modname = "brain.empire_%s_integration" % ident
        path = os.path.join(ROOT, "brain", "empire_%s_integration.py" % ident)
        if not os.path.isfile(path):
            drift.append((spec.get("slug"), ident, "module missing"))
            continue
        try:
            mod = importlib.import_module(modname)
            info = getattr(mod, "%s_get_info" % ident)()
        except Exception as exc:  # noqa: BLE001
            drift.append((spec.get("slug"), ident, "import: %s" % exc))
            continue
        if info.get("domain") != spec.get("domain"):
            drift.append((spec.get("slug"), ident,
                          "domain %r -> %r" % (info.get("domain"), spec.get("domain"))))
        elif not str(info.get("url", "")).startswith("https://github.com/"):
            drift.append((spec.get("slug"), ident, "url %r" % info.get("url")))

    print("manifest rows: %d" % len(rows))
    print("modules with drift: %d" % len(drift))
    for slug, ident, why in drift[:80]:
        print("  %-52s %s" % (slug, why))

    if args.fix and drift:
        fixed = 0
        seen = set()
        for slug, ident, _why in drift:
            if ident in seen:
                continue
            seen.add(ident)
            spec = next((r for r in rows if er.slug_of(r) == ident), None)
            if spec is None:
                continue
            path, text = builder.render(spec)
            path.write_text(text, encoding="utf-8")
            fixed += 1
        print("regenerated %d modules" % fixed)
    return 0 if not drift else 1


if __name__ == "__main__":
    sys.exit(main())

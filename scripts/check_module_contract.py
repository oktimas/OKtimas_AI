# -*- coding: utf-8 -*-
"""Diagnose which manifest module breaks the test_empire_550 contract.

Checks the exact assertions of
`tests/test_empire_550.py::ModuleContractTests::test_every_module_imports_and_honours_contract`
and prints the failing slug + reason, so a regression is named instead of guessed.

Usage: python scripts/check_module_contract.py [--limit 0]
"""
from __future__ import annotations

import argparse
import importlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    from brain import empire_repos as er

    specs = er.specs()
    if args.limit:
        specs = specs[:args.limit]
    bad = []
    for spec in specs:
        ident = er.slug_of(spec)
        slug = spec.get("slug")
        try:
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
        except Exception as exc:  # noqa: BLE001
            bad.append((slug, "import %s: %s" % (type(exc).__name__, exc)))
            continue
        try:
            if not getattr(mod, "is_%s_available" % ident)():
                bad.append((slug, "is_available() False"))
                continue
            info = getattr(mod, "%s_get_info" % ident)()
            if not isinstance(info, dict):
                bad.append((slug, "info not dict"))
            elif info.get("slug") != spec["slug"]:
                bad.append((slug, "info slug %r != %r" % (info.get("slug"), spec["slug"])))
            elif not str(info.get("url", "")).startswith("https://github.com/"):
                bad.append((slug, "info url %r" % info.get("url")))
            elif "ops" not in info:
                bad.append((slug, "info has no ops"))
            elif not info.get("available"):
                bad.append((slug, "info available False"))
            out = getattr(mod, "%s_run" % ident)("__missing_op__")
            if out.get("ok"):
                bad.append((slug, "__missing_op__ returned ok=True"))
            elif "error" not in out:
                bad.append((slug, "__missing_op__ gave no error key"))
        except Exception as exc:  # noqa: BLE001
            bad.append((slug, "contract %s: %s" % (type(exc).__name__, exc)))

    print("specs checked: %d" % len(specs))
    print("contract failures: %d" % len(bad))
    for slug, why in bad[:60]:
        print("  %-52s %s" % (slug, why))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

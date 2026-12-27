#!/usr/bin/env python3
"""Safety pre-check before quarantining dead modules.

The dead-code audit proves a module is unreferenced by .py/.md files.  This check
closes the remaining gap: the module must also not be named in the data files
(`empire_specs.json`, repo cards, tool index JSONs) — otherwise moving it would
break a registry entry that points at it by name.

Run: python scripts/check_quarantine_safety.py [--audit brain/data/dead_code_2026-12-18.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit", default=str(DATA / "dead_code_2026-12-18.json"))
    args = ap.parse_args()

    audit = json.loads(Path(args.audit).read_text(encoding="utf-8"))
    candidates = [m.split(".")[-1] for m in audit.get("quarantine_modules") or []]
    print("candidates: %d" % len(candidates))

    suspicious = []
    # the audit's own output and any quarantine manifest naturally name every
    # candidate — they are reports, not references
    files = [p for p in DATA.glob("*.json")
             if not p.name.startswith(("dead_code", "quarantine"))]
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for stem in candidates:
            if stem in text:
                suspicious.append((stem, path.name))
    print("data files scanned: %d" % len(files))
    if suspicious:
        print("REFERENCED IN DATA — do not quarantine these:")
        for stem, fname in sorted(set(suspicious))[:40]:
            print("  %-45s %s" % (stem, fname))
    else:
        print("clean: no candidate is named in any data file")
    return 0 if not suspicious else 1


if __name__ == "__main__":
    sys.exit(main())

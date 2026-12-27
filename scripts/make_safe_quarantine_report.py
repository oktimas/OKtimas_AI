#!/usr/bin/env python3
"""Produce the quarantine report that is actually safe to apply.

Takes the dead-code audit, drops every module that is still named in a data file
(`repo_verification.json`, `deep_census.json`, `ecosystem_manifest_*.json`, …) and
writes the filtered report to the path `quarantine_dead_modules.py` reads.

Run: python scripts/make_safe_quarantine_report.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
SRC = DATA / "dead_code_report.json"
DST = DATA / "dead_code_2026-12-18.json"


def main() -> int:
    audit = json.loads(SRC.read_text(encoding="utf-8"))
    candidates = list(audit.get("quarantine_modules") or [])
    data_files = [p for p in DATA.glob("*.json")
                  if not p.name.startswith(("dead_code", "quarantine"))]

    texts = {}
    for path in data_files:
        try:
            texts[path.name] = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

    keep, dropped = [], []
    for module in candidates:
        stem = module.split(".")[-1]
        hit = [name for name, text in texts.items() if stem in text]
        (dropped if hit else keep).append({"module": module, "named_in": hit})

    filtered = dict(audit)
    filtered["quarantine_modules"] = [row["module"] for row in keep]
    filtered["quarantine_dropped"] = dropped
    filtered["quarantine_note"] = (
        "Filtered on 2026-12-19: modules still named in a data file are kept "
        "(a registry entry may point at them by name); only the rest is quarantined.")
    DST.write_text(json.dumps(filtered, indent=1, ensure_ascii=False), encoding="utf-8")

    print("candidates %d · safe %d · kept %d" % (len(candidates), len(keep), len(dropped)))
    for row in dropped:
        print("  kept  %-45s named in %s" % (row["module"], ", ".join(row["named_in"][:2])))
    print("wrote %s" % DST.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())

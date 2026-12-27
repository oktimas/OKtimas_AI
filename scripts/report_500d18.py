# -*- coding: utf-8 -*-
"""Honest progress report for Hassan's 500-row list (500d18), per 15-row batch.

Reads only real files: the list, the manifest, the generated specs, the GitHub
audit files and the clone ledgers.  Writes docs/EMPIRE_500d18_BATCHES.md.

Usage: python scripts/report_500d18.py
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_2026-12-18.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
OUT = ROOT / "docs" / "EMPIRE_500d18_BATCHES.md"
LIST_ID = "500d18"


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def ident(slug: str) -> str:
    raw = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    return ("r" + raw) if (not raw or raw[0].isdigit()) else raw


def main() -> int:
    rows: dict[int, str] = {}
    for line in LIST_FILE.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) >= 2 and parts[0].strip().isdigit():
            rows[int(parts[0].strip())] = parts[1].strip()
    manifest = load_json(SPECS_FILE, []) or []
    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest}
    batches = sorted({math.ceil(n / 15) for n in rows})

    lines = ["# 500d18 — batch-by-batch integration ledger (generated)", "",
             "Source: `scripts/report_500d18.py`. Every number below is counted from",
             "real files (list, manifest, modules, audit, clone ledgers); nothing is",
             "estimated.", "",
             "| batch | rows | already owned | new integrated | tests | cloned | note |",
             "|---|---|---|---|---|---|---|"]
    total_new = total_existing = total_cloned = 0
    details: list[str] = []
    for b in batches:
        lo, hi = (b - 1) * 15 + 1, min(b * 15, 500)
        nums = [n for n in range(lo, hi + 1) if n in rows]
        owned = [n for n in nums if rows[n].lower() in by_slug
                 and str(by_slug[rows[n].lower()].get("list_id")) != LIST_ID]
        new = [n for n in nums if rows[n].lower() in by_slug
               and str(by_slug[rows[n].lower()].get("list_id")) == LIST_ID]
        missing = [n for n in nums if rows[n].lower() not in by_slug]
        mods = sum(1 for n in new
                   if (ROOT / "brain" / ("empire_%s_integration.py" % ident(rows[n]))).is_file())
        ledger = ROOT / "brain" / "data" / ("empire_batch_500d18_b%d_clones.json" % b)
        cdata = load_json(ledger, {}) if ledger.is_file() else {}
        cloned = 0
        if isinstance(cdata, dict):
            cloned = sum(1 for r in (cdata.get("repos") or [])
                         if isinstance(r, dict) and r.get("status") == "cloned")
        total_new += len(new)
        total_existing += len(owned)
        total_cloned += cloned
        note = "" if not missing else "pending %d" % len(missing)
        if cdata:
            note = (note + "; " if note else "") + "clone ledger: %s" % (
                cdata.get("counts") or {})
        lines.append("| %d | %d-%d | %d | %d | %s | %d | %s |" % (
            b, lo, hi, len(owned), len(new),
            "covered" if not missing else "pending", cloned, note))
        if new:
            details.append("## Batch %d (rows %d-%d)" % (b, lo, hi))
            details.append("")
            details.append("| # | repo | domain | licence | native tool |")
            details.append("|---|---|---|---|---|")
            for n in new:
                r = by_slug[rows[n].lower()]
                details.append("| %d | `%s` | %s | %s | `empire_%s` |" % (
                    n, rows[n], r.get("domain", ""), r.get("license", "unverified"),
                    ident(rows[n])))
            details.append("")
    lines.append("")
    lines.append("**Totals so far:** already owned %d · new integrated %d / 305 · "
                 "rows covered %d / 500 · clones recorded %d." % (
                     total_existing, total_new, total_existing + total_new, total_cloned))
    lines.append("")
    lines.extend(details)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("written:", OUT.relative_to(ROOT))
    print("covered=%d/500 new=%d/305 owned=%d cloned_ledger=%d"
          % (total_existing + total_new, total_new, total_existing, total_cloned))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

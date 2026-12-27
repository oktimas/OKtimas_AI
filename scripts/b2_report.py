"""Per-row ledger for programme B2 (link + licence + ops truth).

Run: python scripts/b2_report.py [--quiet]
Writes docs/PROGRAMME_B2_LEDGER.md and docs/PROGRAMME_B2_LEDGER.json.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
MD = ROOT / "docs" / "PROGRAMME_B2_LEDGER.md"
JS = ROOT / "docs" / "PROGRAMME_B2_LEDGER.json"
MD_B3 = ROOT / "docs" / "PROGRAMME_B3_LEDGER.md"
JS_B3 = ROOT / "docs" / "PROGRAMME_B3_LEDGER.json"


def build(programme: str = "B2") -> dict:
    from brain import programme_b2 as b2
    rows = b2.specs(programme)
    active = [r for r in rows if not r.get("duplicate_of")]
    lic = Counter(str(r.get("license")) for r in active)
    links = Counter(str(r.get("link_status")) for r in active)
    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "programme": programme,
        "rows": len(rows), "active": len(active),
        "duplicates": [r for r in rows if r.get("duplicate_of")],
        "links": dict(links.most_common()),
        "licences": dict(lic.most_common()),
        "ops_total": sum(len(r["ops"]) for r in active),
        "by_category": dict(Counter(r["category"] for r in rows).most_common()),
        "by_domain": dict(Counter(r.get("domain") for r in rows).most_common()),
        "rows_detail": rows,
    }


def render(data: dict) -> str:
    lines = [
        "# PROGRAMME %s — per-row ledger" % data.get("programme", "B2"), "",
        "_generated: %s_" % data["generated_at"], "",
        "| | |", "|---|---|",
        "| rows | %d |" % data["rows"],
        "| active | %d |" % data["active"],
        "| duplicates | %d |" % len(data["duplicates"]),
        "| ops assigned | %d |" % data["ops_total"],
        "| links | %s |" % data["links"],
        "| licences | %s |" % data["licences"], "",
        "## Duplicates (not registered)", "",
        "| # | Repo | Why |", "|---|---|---|",
    ]
    for row in data["duplicates"]:
        lines.append("| %d | %s | %s |" % (row["num"], row["slug"], row["duplicate_of"]))
    lines += ["", "## Rows", "",
              "| # | Repo | Category | Domain | Link | Licence | Canonical candidate | Ops |",
              "|---|---|---|---|---|---|---|---|"]
    for row in data["rows_detail"]:
        status = row.get("link_status", "unchecked")
        mark = {"ok": "live", "live_canonical": "live (canonical)",
                "org": "org (live page)",
                "dead_confirmed": "dead (confirmed)"}.get(status, status)
        canonical = row.get("canonical_slug", "")
        lines.append("| %d | [%s](https://github.com/%s) | %s | %s | %s | %s | %s | %s |" % (
            row["num"], row["name"], row["slug"], row["category"], row.get("domain", ""),
            mark, row.get("license", "unverified"),
            ("[%s](https://github.com/%s)" % (canonical, canonical)) if canonical else "-",
            ", ".join(row["ops"])))
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--programme", default="B2", choices=["B2", "B3"])
    args = ap.parse_args()
    data = build(args.programme)
    js_path, md_path = (JS, MD) if args.programme == "B2" else (JS_B3, MD_B3)
    js_path.write_text(json.dumps({k: v for k, v in data.items() if k != "rows_detail"} |
                                  {"rows": data["rows_detail"]}, indent=1, ensure_ascii=False),
                       encoding="utf-8")
    md_path.write_text(render(data), encoding="utf-8")
    if not args.quiet:
        print("\n".join(render(data).splitlines()[:16]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

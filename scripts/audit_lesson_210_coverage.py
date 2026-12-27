"""Coverage audit for Hassan's tenth list (210 rows, 2026-12-16).

Answers one question with evidence: which of the 210 rows are ALREADY in the
programme (never re-integrated), which exist under a renamed slug, and which are
genuinely new rows that must be seeded.

    python scripts/audit_lesson_210_coverage.py            # human report
    python scripts/audit_lesson_210_coverage.py --json     # machine payload
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST = ROOT / "brain" / "data" / "empire_user_list_210.txt"
SPECS = ROOT / "brain" / "data" / "empire_specs.json"
BRAIN = ROOT / "brain"


def list_rows() -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    for line in LIST.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "|" not in line:
            continue
        num, slug = line.split("|", 1)
        out.append((int(num.strip()), slug.strip()))
    return out


def norm(slug: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")


def ident(slug: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    rows = list_rows()
    specs = json.loads(SPECS.read_text(encoding="utf-8"))
    by_slug = {str(r.get("slug", "")).lower(): r for r in specs if isinstance(r, dict)}
    by_name: dict[str, list[dict]] = {}
    for r in specs:
        if not isinstance(r, dict):
            continue
        name = str(r.get("slug", "")).rsplit("/", 1)[-1].lower()
        by_name.setdefault(name, []).append(r)

    integrated, variants, new = [], [], []
    for num, slug in rows:
        hit = by_slug.get(slug.lower())
        if hit is not None:
            integrated.append({"num": num, "slug": slug, "list_id": hit.get("list_id"),
                               "name": hit.get("name"), "domain": hit.get("domain"),
                               "module": ident(str(hit.get("slug"))) + ".py"})
            continue
        name = slug.rsplit("/", 1)[-1].lower()
        cands = [c for c in by_name.get(name, [])
                 if str(c.get("slug", "")).lower() != slug.lower()]
        if cands:
            variants.append({"num": num, "slug": slug,
                             "candidates": [{"slug": c.get("slug"), "list_id": c.get("list_id"),
                                             "name": c.get("name"), "domain": c.get("domain")}
                                            for c in cands[:3]]})
            continue
        new.append({"num": num, "slug": slug})

    payload = {"total": len(rows), "integrated": integrated, "variants": variants, "new": new}
    if args.json:
        print(json.dumps(payload, indent=1, ensure_ascii=False))
        return 0

    print("rows %d | already integrated %d | renamed variant %d | new %d"
          % (len(rows), len(integrated), len(variants), len(new)))
    print("\n-- already integrated (skipped, never re-integrated) --")
    for r in integrated:
        print("%3d  %-55s list=%-6s domain=%s" % (r["num"], r["slug"], r["list_id"], r["domain"]))
    print("\n-- renamed/other-owner variant (needs a decision) --")
    for r in variants:
        print("%3d  %-55s -> %s" % (r["num"], r["slug"],
                                    ", ".join("%s(%s)" % (c.get("slug"), c.get("list_id"))
                                              for c in r["candidates"])))
    print("\n-- new rows --")
    for r in new:
        print("%3d  %s" % (r["num"], r["slug"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

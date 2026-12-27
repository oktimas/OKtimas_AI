#!/usr/bin/env python3
"""Resolve Hassan's list #141-#160 against the live GitHub check and manifest.

Inputs
    brain/data/empire_user_list_141_160.txt
    brain/data/empire_batch_141_160_url_check.json
    brain/data/empire_specs.json

Output
    brain/data/empire_batch_141_160_status.json

Verdicts
    integrated  row's canonical repo is already in the manifest -> never re-seeded
    new         verified repo not in manifest -> seeded by this batch
    missing     no verifiable upstream repo

Run: python scripts/resolve_batch_141_160_coverage.py [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_141_160.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_url_check.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_status.json"
LIST_ID = "141_160"

# Proposed domain for the new rows; all are existing empire domains.
# Kept here so evidence can be regenerated before seeding.
PROPOSED_DOMAINS = {
    141: "email-server",
    142: "email-server",
    143: "email-server",
    144: "email-server",
    146: "datetime",
    147: "datetime",
    148: "datetime",
    149: "scheduling",
    150: "datetime",
    151: "task-queue",
    155: "email-server",
}


def _norm(slug: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")


def _ident(slug: str) -> str:
    ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    return ("r" + ident) if (not ident or ident[0].isdigit()) else ident


def list_rows() -> list[tuple[int, str]]:
    rows = []
    for raw in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "|" not in line:
            continue
        num, slug = line.split("|", 1)
        rows.append((int(num.strip()), slug.strip()))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    rows = list_rows()
    check = json.loads(CHECK_FILE.read_text(encoding="utf-8"))
    checks = {int(k): v for k, v in (check.get("rows") or {}).items()}
    specs = json.loads(SPECS_FILE.read_text(encoding="utf-8"))

    by_slug: dict[str, dict] = {}
    by_norm: dict[str, dict] = {}
    for r in specs:
        if not isinstance(r, dict):
            continue
        slug = str(r.get("slug", ""))
        by_slug[slug.lower()] = r
        by_norm.setdefault(_norm(slug), r)

    status: list[dict] = []
    for num, listed in rows:
        c = checks.get(num, {})
        st = str(c.get("status", "unchecked"))
        canonical = str(c.get("full_name") or listed)
        resolution = str(c.get("resolution") or "direct")
        rename = canonical.lower() != listed.lower()
        hit = by_slug.get(listed.lower()) or by_slug.get(canonical.lower())
        hit_norm = hit or by_norm.get(_norm(listed)) or by_norm.get(_norm(canonical))
        if st != "ok":
            verdict = "missing" if st == "not-found" else "error"
            entry = {
                "num": num,
                "listed_as": listed,
                "canonical": canonical,
                "verdict": verdict,
                "github_status": st,
                "listed_status": c.get("listed_status", st),
                "resolution": resolution,
                "note": c.get("note", ""),
                "renamed": rename,
            }
        elif hit_norm is not None:
            verdict = "integrated"
            entry = {
                "num": num,
                "listed_as": listed,
                "canonical": canonical,
                "verdict": verdict,
                "github_status": st,
                "listed_status": c.get("listed_status", st),
                "resolution": resolution,
                "note": c.get("note", ""),
                "programme_slug": hit_norm.get("slug"),
                "list_id": hit_norm.get("list_id"),
                "domain": hit_norm.get("domain"),
                "license": hit_norm.get("license"),
                "module": "brain/empire_%s_integration.py" % _ident(str(hit_norm.get("slug"))),
                "renamed": rename,
            }
        else:
            verdict = "new"
            entry = {
                "num": num,
                "listed_as": listed,
                "canonical": canonical,
                "verdict": verdict,
                "github_status": st,
                "listed_status": c.get("listed_status", st),
                "resolution": resolution,
                "note": c.get("note", ""),
                "domain": PROPOSED_DOMAINS.get(num, "general"),
                "license": c.get("license") or "NOASSERTION",
                "size_kb": c.get("size_kb"),
                "archived": c.get("archived"),
                "default_branch": c.get("default_branch"),
                "description": c.get("description") or "",
                "stars": c.get("stars"),
                "renamed": rename,
            }
        status.append(entry)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_id": LIST_ID,
        "total": len(status),
        "counts": {
            v: sum(1 for r in status if r["verdict"] == v)
            for v in ("integrated", "new", "missing", "error")
        },
        "rows": status,
    }
    OUT_FILE.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    if args.json:
        print(json.dumps(payload, indent=1, ensure_ascii=False))
        return 0
    print("rows %d | integrated %d | new %d | missing %d | error %d"
          % (payload["total"], payload["counts"]["integrated"],
             payload["counts"]["new"], payload["counts"]["missing"],
             payload["counts"]["error"]))
    print("\n-- NEW rows to seed --")
    for r in status:
        if r["verdict"] == "new":
            print("%3d  %-38s -> %-38s domain=%-13s api_lic=%s"
                  % (r["num"], r["listed_as"], r["canonical"], r["domain"], r["license"]))
    print("\n-- integrated rows (not re-seeded) --")
    for r in status:
        if r["verdict"] == "integrated":
            print("%3d  %-38s owned by list %-5s (%s)"
                  % (r["num"], r["listed_as"], r["list_id"], r["programme_slug"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

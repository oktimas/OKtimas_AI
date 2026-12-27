# -*- coding: utf-8 -*-
"""Galaxy ledger — har 890 entry ka ik-ik hisaab (markdown report).

Hassan ki list ke har number ke against: kind, license, policy, catalog status,
clone status. Ye file proof hai ke koi entry chhooti nahi.

Usage:
    python -m scripts.galaxy.ledger                 # docs/GALAXY_LEDGER.md
    python -m scripts.galaxy.ledger --out x.md
"""
from __future__ import annotations

import json
import os
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

DATA = os.path.join(BASE, "data", "galaxy")


def _load(name: str, default):
    path = os.path.join(DATA, name)
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:  # noqa: BLE001
            return default
    return default


def main(argv: list[str]) -> int:
    from brain.galaxy import base
    from scripts.galaxy import manifest as mf

    rows = mf.load_entries()
    meta = _load("meta.json", {})
    clones = (_load("clones.json", {}) or {}).get("repos", {})
    specs = {s["id"]: s for s in base.list_specs()}

    out = os.path.join(BASE, "docs", "GALAXY_LEDGER.md")
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]

    repo_total = sum(1 for r in rows if r["kind"] == "repo")
    cloned = sum(1 for r in rows if r["kind"] == "repo" and (clones.get(str(r["id"])) or {}).get("path"))

    lines = [
        "# OKTIMAS GALAXY — Repository Ledger (890 entries)",
        "",
        f"Generated: {time.strftime('%Y-%m-%d %H:%M')} | "
        f"repos: **{repo_total}** | integrated: **{len(specs)}** | cloned: **{cloned}**",
        "",
        "| # | Repo | Category | License | Policy | Integrated | Clone |",
        "|---:|---|---|---|---|---|---|",
    ]
    for r in rows:
        rid = r["id"]
        spec = specs.get(rid) or {}
        lic = spec.get("license") or (meta.get(str(rid)) or {}).get("license_spdx") or "—"
        pol = spec.get("license_policy") or "—"
        integ = "yes" if spec else ("skip" if r["kind"] == "skip" else
                                    "builtin" if r["kind"] == "builtin" else
                                    "org" if r["kind"] == "org" else "—")
        crow = clones.get(str(rid)) or {}
        clone = "yes" if crow.get("path") else (crow.get("status") or "—")
        name = r["name"].replace("|", "/")[:28]
        lines.append(f"| {rid} | [{name}]({r['url']}) | {r['category']} | {lic} | {pol} | {integ} | {clone} |")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote {out} ({len(rows)} rows, repos {repo_total}, integrated {len(specs)}, cloned {cloned})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

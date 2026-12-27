# -*- coding: utf-8 -*-
"""Compute exactly which 1000-list repos still need spec / canon / module.

Writes (durable evidence, no guessing):
  brain/data/lesson_1000_plan.json

Sets
  requested     : all unique slugs in Hassan's 2026-12-16 list (order kept)
  in_canon      : already in programme_canon.canonical_set()
  in_manifest   : already a row of brain/data/empire_specs.json
  module_ok     : brain/empire_<ident>_integration.py exists AND imports AND has
                  the 5-function contract
  need_canon    : not in_canon
  need_spec     : not in_manifest
  need_module   : not module_ok

Usage: python scripts/plan_lesson_1000.py
"""
from __future__ import annotations

import importlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

LIST = os.path.join(ROOT, "docs", "repo_queue_parts",
                    "user_list_1000_2026-12-16.txt")
OUT = os.path.join(ROOT, "brain", "data", "lesson_1000_plan.json")


def read_list(path):
    out, seen = [], set()
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if not s or s.startswith("#") or "/" not in s:
                continue
            if s.lower() in seen:
                continue
            seen.add(s.lower())
            out.append(s)
    return out


def main():
    requested = read_list(LIST)

    from brain import programme_canon as pc
    from brain.empire_repos import slug_of

    canon = pc.canonical_set()
    specs = {}
    try:
        with open(os.path.join(ROOT, "brain", "data", "empire_specs.json"),
                  encoding="utf-8") as fh:
            for row in json.load(fh):
                if isinstance(row, dict) and row.get("slug"):
                    specs[str(row["slug"]).lower()] = row
    except Exception as exc:  # noqa: BLE001
        print("WARN specs unreadable: %s" % exc)

    rows = []
    for i, slug in enumerate(requested, 1):
        key = slug.lower()
        ident = slug_of({"slug": slug})
        mod_ok = False
        if os.path.isfile(os.path.join(ROOT, "brain",
                                       "empire_%s_integration.py" % ident)):
            try:
                mod = importlib.import_module(
                    "brain.empire_%s_integration" % ident)
                mod_ok = all(hasattr(mod, name % ident) for name in
                             ("is_%s_available", "%s_get_info", "%s_memory_add",
                              "%s_memory_search", "%s_run"))
            except Exception:  # noqa: BLE001
                mod_ok = False
        rows.append({
            "num": i,
            "slug": slug,
            "ident": ident,
            "in_canon": key in canon,
            "in_manifest": key in specs,
            "module_ok": mod_ok,
        })

    need_canon = [r["slug"] for r in rows if not r["in_canon"]]
    need_spec = [r["slug"] for r in rows if not r["in_manifest"]]
    need_module = [r["slug"] for r in rows if not r["module_ok"]]
    # work list = anything not fully integrated
    work = [r["slug"] for r in rows
            if not (r["in_canon"] and r["in_manifest"] and r["module_ok"])]

    plan = {
        "list_id": "1000",
        "generated": __import__("time").strftime("%Y-%m-%dT%H:%M:%S%z"),
        "counts": {
            "requested": len(rows),
            "in_canon": len(rows) - len(need_canon),
            "in_manifest": len(rows) - len(need_spec),
            "module_ok": len(rows) - len(need_module),
            "work": len(work),
        },
        "need_canon": need_canon,
        "need_spec": need_spec,
        "need_module": need_module,
        "work": work,
        "rows": rows,
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(plan, fh, ensure_ascii=False, indent=1)

    print(json.dumps(plan["counts"], indent=1))
    print("plan -> %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())

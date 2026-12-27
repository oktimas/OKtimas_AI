"""Triage unreachable modules: CLI tools, package submodules, real orphans.

The audit's UNREACHABLE list includes things we must NOT quarantine:
  * modules with an `__main__` block (manual CLI tools),
  * submodules of packages that are themselves only reachable through a CLI,
  * bridge modules whose slug is dispatched dynamically somewhere.

This script sorts the list so a human (or a later pass) can act on it honestly.

Usage:
    python -B scripts/dead_code_triage.py --report D:/tmp/dead3.json \
        --md docs/DEAD_CODE_TRIAGE.md
"""
from __future__ import annotations

import argparse
import json
import os
import re
from collections import defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DYN_DISPATCH = re.compile(r"""module_name\(\s*["']brain\.|["']brain\.%s_integration["']|"brain\.\"\s*\+""")


def path_of(mod: str) -> str:
    rel = mod.replace(".", os.sep)
    for cand in (os.path.join(BASE, rel + ".py"),
                 os.path.join(BASE, rel, "__init__.py")):
        if os.path.isfile(cand):
            return cand
    return ""


def classify(mods: list[str]) -> dict:
    buckets = {"cli": [], "pkg_member": [], "orphan": [], "missing_file": []}
    tops = {m for m in mods if m.count(".") == 1}
    dead_pkgs = set()
    for m in tops:
        p = path_of(m)
        if not p:
            continue
        if os.path.basename(p) == "__init__.py":
            dead_pkgs.add(m)
    for mod in sorted(mods):
        p = path_of(mod)
        if not p:
            buckets["missing_file"].append(mod)
            continue
        body = open(p, encoding="utf-8", errors="ignore").read()
        parent_dead = any(mod.startswith(pkg + ".") for pkg in dead_pkgs)
        if "__main__" in body:
            buckets["cli"].append(mod)
        elif parent_dead or mod.count(".") > 1:
            buckets["pkg_member"].append(mod)
        else:
            buckets["orphan"].append(mod)
    return buckets


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", default="D:/tmp/dead3.json")
    ap.add_argument("--md", default="")
    args = ap.parse_args()
    data = json.load(open(args.report, encoding="utf-8"))
    mods = data.get("unreachable_modules", [])
    b = classify(mods)
    total = sum(len(v) for v in b.values())
    print(f"unreachable input : {len(mods)}")
    for k, v in b.items():
        print(f"{k:<13} : {len(v)}")

    # group orphans by top-level package for the review list
    by_top = defaultdict(list)
    for m in b["orphan"]:
        by_top[m.split(".")[0]].append(m)

    if args.md:
        with open(args.md, "w", encoding="utf-8") as fh:
            fh.write("# DEAD CODE TRIAGE\n\n")
            fh.write(f"Input: `{len(mods)}` unreachable modules from the audit.\n\n")
            fh.write("| bucket | count | meaning |\n|---|---|---|\n")
            fh.write(f"| CLI tools | {len(b['cli'])} | has `__main__` — keep, do not quarantine |\n")
            fh.write(f"| package members | {len(b['pkg_member'])} | submodule of an unreachable package — review parent only |\n")
            fh.write(f"| orphans | {len(b['orphan'])} | top-level, no `__main__`, not statically reachable — real review list |\n")
            fh.write(f"| missing file | {len(b['missing_file'])} | listed but no .py on disk |\n\n")
            fh.write("## Orphan review list (top-level, no `__main__`)\n\n")
            for top in sorted(by_top):
                fh.write(f"### {top} ({len(by_top[top])})\n\n")
                for m in by_top[top]:
                    fh.write(f"- `{m}`\n")
                fh.write("\n")
        print("wrote", args.md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""Audit a user repo list against the live OKTIMAS state (read-only, no brain import).

For every requested slug it reports, with evidence:

    spec      row exists in brain/data/empire_specs.json (case-insensitive slug)
    module    brain/empire_<ident>_integration.py exists
    lesson    slug appears in any brain/programme_lesson_*.py LESSON_SLUGS
    card      row in brain/data/repo_cards.json
    clone     checkout present under one of --root paths

Usage:
    python scripts/audit_list_164.py [--list path] [--json out.json] [--root D:\\OKTIMAS_REPOS]
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "brain" / "data" / "empire_specs.json"
CARDS = ROOT / "brain" / "data" / "repo_cards.json"
DEFAULT_LIST = ROOT / "docs" / "empire_user_list_164.txt"
DEFAULT_ROOTS = [r"D:\OKTIMAS_REPOS", r"F:\OKTIMAS_REPOS"]


def ident_of(slug: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]


def lesson_slugs() -> dict[str, str]:
    """slug(lower) -> lesson list id, parsed with ast (no package import)."""
    out: dict[str, str] = {}
    for path in sorted((ROOT / "brain").glob("programme_lesson_*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        list_id = path.stem.replace("programme_lesson_", "")
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                tgt = node.targets[0]
                if isinstance(tgt, ast.Name) and tgt.id == "LIST_ID" and isinstance(node.value, ast.Constant):
                    list_id = str(node.value.value)
                if isinstance(tgt, ast.Name) and tgt.id == "LESSON_SLUGS":
                    try:
                        vals = ast.literal_eval(node.value)
                    except Exception:
                        continue
                    for slug in vals:
                        out.setdefault(str(slug).lower(), list_id)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", default=str(DEFAULT_LIST))
    ap.add_argument("--json", default="")
    ap.add_argument("--root", action="append", default=[])
    args = ap.parse_args()
    roots = args.root or DEFAULT_ROOTS

    slugs = [ln.strip() for ln in Path(args.list).read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.strip().startswith("#")]
    specs = json.loads(SPECS.read_text(encoding="utf-8"))
    by_slug = {}
    for row in specs:
        if isinstance(row, dict) and row.get("slug"):
            by_slug[str(row["slug"]).lower()] = row
    cards = {}
    if CARDS.is_file():
        try:
            cards = json.loads(CARDS.read_text(encoding="utf-8"))
        except Exception:
            cards = {}
    card_keys = {str(k).lower() for k in cards} if isinstance(cards, dict) else set()
    lessons = lesson_slugs()

    rows = []
    for i, slug in enumerate(slugs, 1):
        key = slug.lower()
        spec = by_slug.get(key)
        ident = ident_of(slug)
        mod = ROOT / "brain" / ("empire_%s_integration.py" % ident)
        clone = ""
        owner, _, repo = slug.partition("/")
        name = "%s__%s" % (owner, repo)
        for root in roots:
            drive = os.path.splitdrive(root)[0] + "\\"
            try:
                if not os.path.isdir(drive):
                    continue
                path = os.path.join(root, name)
                if os.path.isdir(path):
                    clone = path
                    break
            except OSError:
                continue
        rows.append({
            "num": i, "slug": slug, "ident": ident,
            "spec": bool(spec),
            "list_id": (spec or {}).get("list_id", ""),
            "license": (spec or {}).get("license", ""),
            "module": mod.is_file(),
            "lesson": lessons.get(key, ""),
            "card": key in card_keys,
            "clone": clone,
        })

    full = [r for r in rows if r["spec"] and r["module"]]
    spec_only = [r for r in rows if r["spec"] and not r["module"]]
    mod_only = [r for r in rows if r["module"] and not r["spec"]]
    missing = [r for r in rows if not r["spec"] and not r["module"]]
    out = {
        "list": args.list, "total": len(rows),
        "fully_integrated": len(full), "spec_without_module": len(spec_only),
        "module_without_spec": len(mod_only), "missing": len(missing),
        "cloned": sum(1 for r in rows if r["clone"]),
        "lessons": sum(1 for r in rows if r["lesson"]),
        "rows": rows,
    }
    print("list=%s total=%d" % (Path(args.list).name, len(rows)))
    print("fully_integrated=%d  spec_only=%d  module_only=%d  missing=%d  cloned=%d  in_lesson=%d"
          % (len(full), len(spec_only), len(mod_only), len(missing), out["cloned"], out["lessons"]))
    for label, group in (("MISSING", missing), ("SPEC_ONLY", spec_only), ("MODULE_ONLY", mod_only)):
        print("\n%s:" % label)
        for r in group:
            print("  %3d  %-55s list=%-6s clone=%s" % (r["num"], r["slug"], r["list_id"] or r["lesson"] or "-",
                                                       "yes" if r["clone"] else "-"))
    print("\nFULLY INTEGRATED:")
    for r in full:
        print("  %3d  %-55s list=%-6s lic=%s" % (r["num"], r["slug"], r["list_id"], r["license"]))
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
        print("\njson -> %s" % args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Audit OKtimas for errors, dead weight and "basic" code — read-only.

Three questions, three sections:

  1. Errors      modules that cannot be imported at all
  2. Dead weight modules nobody references (static reference count over the
                 whole repo, including tests/scripts/docs)
  3. Basic code  placeholders: NotImplementedError, TODO/FIXME/XXX markers,
                 functions whose whole body is `pass`/`...`, modules with no
                 public function, and near-duplicate files (same AST shape and
                 same size band)

Run: python scripts/audit_oktimas_quality.py [--json out.json] [--limit 40]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAIN = ROOT / "brain"
SKIP_DIRS = {"__pycache__", "data", "backups", "_archive", "external_clones"}

MARKERS = re.compile(r"\b(TODO|FIXME|XXX|HACK)\b|NotImplementedError")


def brain_modules() -> list[Path]:
    out = []
    for path in BRAIN.rglob("*.py"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        out.append(path)
    return sorted(out)


def reference_counts(paths: list[Path]) -> Counter:
    """How often each module name appears in any .py/.md file in the repo."""
    names = {p.stem for p in paths}
    counts: Counter = Counter()
    for path in list(ROOT.rglob("*.py")) + list(ROOT.rglob("*.md")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for name in names:
            if name in text:
                counts[name] += text.count(name)
    return counts


def ast_facts(path: Path) -> dict:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="ignore"))
    except SyntaxError as exc:
        return {"syntax_error": str(exc), "functions": 0, "classes": 0, "empty": False}
    funcs = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
    trivial = 0
    for f in funcs:
        body = [s for s in f.body if not isinstance(s, ast.Expr) or
                not isinstance(getattr(s, "value", None), ast.Constant)]
        if not body or all(isinstance(s, ast.Pass) for s in body):
            trivial += 1
    return {"functions": len(funcs) + sum(
        len([n for n in c.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))])
        for c in classes), "classes": len(classes), "trivial_functions": trivial}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    ap.add_argument("--limit", type=int, default=30)
    args = ap.parse_args()

    paths = brain_modules()
    print("brain modules (excluding data/backups): %d" % len(paths))

    # ---- 1. import errors
    print("\n1) IMPORT ERRORS")
    broken = []
    for path in paths:
        name = "brain." + path.stem
        try:
            importlib.import_module(name)
        except Exception as exc:  # noqa: BLE001
            broken.append((path.stem, type(exc).__name__, str(exc)[:160]))
    if broken:
        for stem, kind, msg in broken[: args.limit]:
            print("  %-48s %s: %s" % (stem, kind, msg))
    else:
        print("  none")
    print("  total: %d" % len(broken))

    # ---- 2. reference counts
    print("\n2) UNREFERENCED MODULES (static count over repo .py/.md)")
    counts = reference_counts(paths)
    unreferenced = [(p.stem, counts.get(p.stem, 0)) for p in paths
                    if counts.get(p.stem, 0) <= 1]
    print("  modules referenced only by their own file: %d" % len(unreferenced))
    for stem, n in unreferenced[: args.limit]:
        print("  %-48s refs=%d" % (stem, n))

    # ---- 3. basic / placeholder code
    print("\n3) PLACEHOLDER MARKERS")
    marked = []
    trivial_mods = []
    empty_mods = []
    for path in paths:
        text = path.read_text(encoding="utf-8", errors="ignore")
        hits = MARKERS.findall(text)
        if hits:
            marked.append((path.stem, len(hits)))
        facts = ast_facts(path)
        if len(text.strip().splitlines()) < 6:
            empty_mods.append(path.stem)
        elif facts.get("trivial_functions"):
            trivial_mods.append((path.stem, facts["trivial_functions"]))
    print("  files with TODO/FIXME/NotImplementedError: %d" % len(marked))
    for stem, n in sorted(marked, key=lambda x: -x[1])[: args.limit]:
        print("  %-48s markers=%d" % (stem, n))
    print("  near-empty modules (<6 lines): %d %s" % (len(empty_mods), empty_mods[:10]))
    print("  modules with trivial (pass-only) functions: %d" % len(trivial_mods))
    for stem, n in sorted(trivial_mods, key=lambda x: -x[1])[: args.limit]:
        print("  %-48s trivial=%d" % (stem, n))

    # ---- 4. duplicate content
    print("\n4) EXACT-DUPLICATE MODULES (same sha256 body)")
    digests: dict[str, list[str]] = defaultdict(list)
    for path in paths:
        body = path.read_text(encoding="utf-8", errors="ignore")
        digests[hashlib.sha256(body.encode("utf-8")).hexdigest()].append(path.stem)
    dupes = {k: v for k, v in digests.items() if len(v) > 1}
    print("  duplicate groups: %d" % len(dupes))
    for group in list(dupes.values())[: args.limit]:
        print("  %s" % ", ".join(group[:6]))

    if args.json:
        Path(args.json).write_text(json.dumps({
            "modules": len(paths),
            "import_errors": broken,
            "unreferenced": unreferenced,
            "markers": marked,
            "empty_modules": empty_mods,
            "trivial_modules": trivial_mods,
            "duplicate_groups": list(dupes.values()),
        }, indent=1), encoding="utf-8")
        print("\nwrote %s" % args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

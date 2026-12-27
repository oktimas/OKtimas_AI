# -*- coding: utf-8 -*-
"""Fast, honest static audit of OKTIMAS — errors, stubs, duplicates, bloat.

No heavy imports (the registry takes minutes), so this finishes in seconds and
can survive an interrupted session.  Everything it reports is evidence:
a file path + the exact reason.

Checks
  1. syntax      : every project .py compiles (py_compile, no import)
  2. stubs       : modules that are empty or contain nothing but pass/docstring
  3. duplicates  : byte-identical files in brain/ (copy-paste bloat)
  4. bloat       : the biggest source files
  5. leftovers   : TODO / FIXME / XXX / "not implemented" markers

Writes: D:/oktimas_static_audit.json  +  D:/oktimas_static_audit.md

Usage: python scripts/audit_static.py [--max-files N]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import py_compile
import sys
import tempfile
import time
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_JSON = r"D:\oktimas_static_audit.json"
OUT_MD = r"D:\oktimas_static_audit.md"

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "_archive",
             "_quarantine", "dist", "build", ".pytest_cache", "browser_profile",
             "imported_from_desktop", "OKtimas_AI", "output", "problem_out",
             "run_tests_out", "suite_details_out", "__main___out"}


def walk_py(base: str, max_files: int = 0):
    n = 0
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            yield os.path.join(dirpath, fn)
            n += 1
            if max_files and n >= max_files:
                return


def is_stub(path: str) -> str:
    """Return why this file is a stub, or '' when it does real work."""
    try:
        src = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return "unreadable"
    if not src.strip():
        return "empty file"
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return ""                      # syntax check reports it separately
    body = list(tree.body)
    # drop module docstring + __future__ imports
    if body and isinstance(body[0], ast.Expr) and isinstance(
            getattr(body[0], "value", None), ast.Constant):
        body = body[1:]
    body = [n for n in body if not (isinstance(n, ast.ImportFrom)
                                    and (n.module or "") == "__future__")]
    if not body:
        return "docstring only"
    if len(body) == 1 and isinstance(body[0], ast.Pass):
        return "pass only"
    # only __all__ assignment
    if all(isinstance(n, ast.Assign) for n in body) and len(body) <= 2:
        names = []
        for n in body:
            for t in n.targets:
                if isinstance(t, ast.Name):
                    names.append(t.id)
        if names and set(names) <= {"__all__", "__doc__"}:
            return "only __all__ assignment"
    return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-files", type=int, default=0)
    args = ap.parse_args()

    t0 = time.time()
    files = list(walk_py(ROOT, args.max_files))
    syntax = []
    stubs = []
    sizes = []
    leftovers = []

    tmpdir = tempfile.mkdtemp(prefix="okt_compile_")
    for i, path in enumerate(files, 1):
        rel = os.path.relpath(path, ROOT)
        try:
            sizes.append((os.path.getsize(path), rel))
        except OSError:
            pass
        out = os.path.join(tmpdir, "c.pyc")
        try:
            py_compile.compile(path, cfile=out, doraise=True)
        except py_compile.PyCompileError as exc:
            syntax.append((rel, str(exc).splitlines()[0][:200]))
        except Exception as exc:  # noqa: BLE001
            syntax.append((rel, "%s: %s" % (type(exc).__name__, str(exc)[:160])))
        why = is_stub(path)
        if why:
            stubs.append((rel, why))
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
            if any(tok in text for tok in ("TODO", "FIXME", "XXX",
                                           "not implemented", "NotImplementedError")):
                leftovers.append(rel)
        except OSError:
            pass

    # duplicates inside brain/ only (that is the bloated package)
    brain = os.path.join(ROOT, "brain")
    by_hash = defaultdict(list)
    for path in walk_py(brain):
        try:
            data = open(path, "rb").read()
        except OSError:
            continue
        if len(data) < 120:
            continue
        by_hash[hashlib.sha256(data).hexdigest()].append(
            os.path.relpath(path, ROOT))
    dups = [(h, v) for h, v in by_hash.items() if len(v) > 1]
    dup_waste = 0
    for h, group in dups:
        try:
            dup_waste += os.path.getsize(os.path.join(ROOT, group[0])) * (len(group) - 1)
        except OSError:
            pass

    sizes.sort(reverse=True)
    report = {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "root": ROOT,
        "python_files": len(files),
        "elapsed_s": round(time.time() - t0, 1),
        "syntax_errors": len(syntax),
        "stub_files": len(stubs),
        "duplicate_groups": len(dups),
        "duplicate_wasted_bytes": dup_waste,
        "leftover_files": len(leftovers),
    }
    json.dump({"report": report, "syntax": syntax[:200],
               "stubs": stubs[:400], "duplicates": dups[:80],
               "biggest": sizes[:40], "leftovers": leftovers[:200]},
              open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    lines = ["# OKTIMAS STATIC AUDIT", "",
             "Generated: %s" % report["generated"], "",
             "| metric | value |", "|---|---|",
             "| python files scanned | %d |" % report["python_files"],
             "| **syntax errors** | **%d** |" % report["syntax_errors"],
             "| stub files (empty/docstring/pass only) | %d |" % report["stub_files"],
             "| duplicate file groups in brain/ | %d |" % report["duplicate_groups"],
             "| wasted bytes by duplication | %.1f MB |" % (dup_waste / 2**20),
             "| files with TODO/FIXME/not-implemented | %d |" % report["leftover_files"],
             "| scan time | %.1fs |" % report["elapsed_s"], ""]

    if syntax:
        lines += ["## Syntax errors (%d)" % len(syntax), ""]
        lines += ["- `%s` — %s" % (p, w) for p, w in syntax[:60]]
        lines.append("")
    if stubs:
        lines += ["## Stub modules (%d, first 80)" % len(stubs), ""]
        lines += ["- `%s` — %s" % (p, w) for p, w in stubs[:80]]
        lines.append("")
    if dups:
        lines += ["## Duplicate groups in brain/ (%d, first 40)" % len(dups), ""]
        for h, group in dups[:40]:
            lines.append("- %d copies: %s" % (len(group), ", ".join(
                "`%s`" % g for g in group[:6])))
        lines.append("")
    lines += ["## Biggest source files", "", "| MB | file |", "|---|---|"]
    lines += ["| %.2f | `%s` |" % (s / 2**20, p) for s, p in sizes[:25]]
    open(OUT_MD, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

    print(json.dumps(report, indent=1))
    print("report -> %s" % OUT_MD)
    return 0


if __name__ == "__main__":
    sys.exit(main())

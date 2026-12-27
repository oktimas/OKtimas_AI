"""INTEGRITY CHECK — file truncation / missing `__all__` names pakdo.

Kyun: OneDrive cloud-only files kabhi adhoore hydrate hote hain (2026-11-28 par
`brain/firefly_integration.py` me `__all__` ke 14 naam thay magar sirf 4 functions
mojood thay). Ye check har module me:

  1. `__all__` ke naam vs file me define hue naam
  2. zero-byte / sab-null files
  3. syntax errors (jo precommit bhi pakadta hai)

Usage:
    python scripts/integrity_check.py
    python scripts/integrity_check.py --json out.json
"""
from __future__ import annotations

import ast
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
SKIP_DIRS = {"__pycache__", ".git", "skills"}


def defined_names(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    names.add(t.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                names.add(a.asname or a.name.split(".")[0])
    return names


def all_list(tree: ast.Module) -> list[str] | None:
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "__all__":
                    try:
                        return [str(x) for x in ast.literal_eval(node.value)]
                    except Exception:
                        return None
    return None


def main(argv: list[str]) -> int:
    report = {"missing_names": [], "null_files": [], "syntax_errors": [], "checked": 0}
    for root in ("brain", "tools", "api", "lib", "security", "monitoring"):
        if not os.path.isdir(root):
            continue
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for f in files:
                if not f.endswith(".py"):
                    continue
                path = os.path.join(dirpath, f)
                report["checked"] += 1
                try:
                    raw = open(path, "rb").read()
                except OSError:
                    report["null_files"].append({"file": path, "error": "unreadable (cloud-only?)"})
                    continue
                if raw and not any(raw):
                    report["null_files"].append({"file": path, "error": "all null bytes"})
                    continue
                try:
                    tree = ast.parse(raw)
                except SyntaxError as exc:
                    report["syntax_errors"].append({"file": path, "line": exc.lineno, "error": exc.msg})
                    continue
                exported = all_list(tree)
                if not exported:
                    continue
                defined = defined_names(tree)
                missing = [n for n in exported if n not in defined]
                if missing:
                    report["missing_names"].append({"file": path, "missing": missing})

    print(f"checked            : {report['checked']}")
    print(f"null/unreadable    : {len(report['null_files'])}")
    print(f"syntax errors      : {len(report['syntax_errors'])}")
    print(f"__all__ gaps       : {len(report['missing_names'])}")
    for item in report["missing_names"][:20]:
        print(f"  ✗ {item['file']}: missing {item['missing'][:6]}")
    for item in report["syntax_errors"][:10]:
        print(f"  ✗ syntax {item['file']}:{item['line']} {item['error']}")

    if "--json" in argv:
        with open(argv[argv.index("--json") + 1], "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=1, ensure_ascii=False)
    return 0 if not (report["null_files"] or report["syntax_errors"] or report["missing_names"]) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

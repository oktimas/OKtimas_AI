"""Optional-import guards ko bulletproof banao.

Masla (2026-11-28 audit): 496 modules sirf `except ImportError` pakadte hain.
Lekin optional packages import ke waqt koi bhi cheez raise kar sakte hain —
browser_use Windows par PermissionError, cv2 AttributeError, OneDrive files
OSError [Errno 22]. Har aisi cheez module — aur uske saath poora feature — gira
deti thi.

Ye script sirf un `try:` blocks ko touch karta hai jinka body **sirf imports**
hai (AST se verify), aur unka `except ImportError:` ko `except Exception:` bana
deta hai. Yani: "agar optional dep kisi bhi wajah se load na ho, to feature
unavailable — core nahi girta."

Usage:
    python scripts/harden_import_guards.py --dry-run
    python scripts/harden_import_guards.py
    python scripts/harden_import_guards.py --report out.json
"""
from __future__ import annotations

import ast
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"node_modules", "frontend", ".git", "__pycache__", "vendor", "_vendor",
             "_archive", ".tmp_test", "repos", "github_research", "external",
             "imported_from_desktop", "anthropics_skills_clone", "claude-skills-collection"}
ROOTS = ("brain", "tools", "lib", "api", "security", "monitoring")

REPLACEMENT = "Exception"


def iter_files() -> list[str]:
    out = []
    for root in ROOTS:
        base = os.path.join(BASE, root)
        if not os.path.isdir(base):
            continue
        for dirpath, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for f in files:
                if f.endswith(".py"):
                    out.append(os.path.join(dirpath, f))
    return out


def _pure_import_body(nodes: list[ast.stmt]) -> bool:
    """Body sirf import + trivial flag assignments ho (e.g. `_OK = True`)."""
    if not nodes:
        return False
    for n in nodes:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        # docstring / pass
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue
        if isinstance(n, ast.Pass):
            continue
        # `_AVAILABLE = True` / `_X = None` — harmless flags
        if isinstance(n, ast.Assign):
            targets_ok = all(isinstance(t, ast.Name) for t in n.targets)
            value_ok = isinstance(n.value, (ast.Constant, ast.Name))
            if targets_ok and value_ok:
                continue
        return False
    return True


def find_targets(tree: ast.AST) -> list[ast.ExceptHandler]:
    targets = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Try):
            continue
        if not _pure_import_body(node.body):
            continue
        for h in node.handlers:
            if not isinstance(h.type, ast.Name) or h.type.id != "ImportError":
                continue
            # `raise` inside handler body (re-raise patterns) chhod do
            if any(isinstance(x, ast.Raise) for x in ast.walk(h)):
                continue
            targets.append(h)
    return targets


def patch_file(path: str, dry: bool) -> int:
    try:
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
    except (OSError, UnicodeDecodeError):
        return 0
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return 0
    targets = find_targets(tree)
    if not targets:
        return 0
    lines = src.splitlines(keepends=True)
    # (lineno, col, end_col, end_lineno)
    spans = sorted(((h.type.lineno, h.type.col_offset, h.type.end_col_offset, h.type.end_lineno)
                    for h in targets), reverse=True)
    for lineno, col, end_col, end_lineno in spans:
        if lineno != end_lineno:
            continue
        line = lines[lineno - 1]
        lines[lineno - 1] = line[:col] + REPLACEMENT + line[end_col:]
    new_src = "".join(lines)
    if not dry:
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(new_src)
    return len(spans)


def main(argv: list[str]) -> int:
    dry = "--dry-run" in argv
    report_path = None
    if "--report" in argv:
        report_path = argv[argv.index("--report") + 1]

    report = {"patched_files": 0, "patched_guards": 0, "files": []}
    for path in iter_files():
        try:
            n = patch_file(path, dry)
        except Exception as exc:  # noqa: BLE001
            print(f"  ! {os.path.relpath(path, BASE)}: {type(exc).__name__}: {exc}")
            continue
        if n:
            report["patched_files"] += 1
            report["patched_guards"] += n
            report["files"].append({"file": os.path.relpath(path, BASE), "guards": n})

    mode = "DRY-RUN" if dry else "APPLIED"
    print(f"{mode}: {report['patched_guards']} guard(s) in {report['patched_files']} file(s)")
    if report_path:
        with open(report_path, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

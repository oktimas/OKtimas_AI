#!/usr/bin/env python
"""Real TODO/FIXME measurement — comments only, not string literals.

Why this exists (measured 2026-12-19): the first hygiene pass counted the words
TODO/FIXME anywhere in a file, so the *audit tools themselves* (which contain
those words as regex patterns) looked like the worst offenders, and 0 files
turned out to be actual stubs. This tool counts what a human means by a TODO:

    * ``# TODO`` / ``# FIXME`` / ``# XXX`` comment tokens (tokenize)
    * ``raise NotImplementedError`` (AST)

Usage: python scripts/todo_truth.py [paths...]
"""
from __future__ import annotations

import ast
import io
import json
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "TODO_TRUTH.json"
DIRS = ("", "brain", "tools", "scripts", "api", "communication", "security")
SKIP = {"node_modules", "__pycache__", ".git", "repos", "external", "_pylibs",
        "_vendor", "site-packages", "_archive", "_quarantine", "skills",
        "skills_world", "installer", "frontend", "vendor", "models"}
PATTERNS = ("todo", "fixme", "xxx")


def marker_truth(path: Path) -> dict:
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    comments: list[tuple[int, str]] = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(raw).readline):
            if tok.type == tokenize.COMMENT:
                comments.append((tok.start[0], tok.string))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    hits = [(ln, text) for ln, text in comments
            if any(p in text.lower() for p in PATTERNS)]
    raises = 0
    try:
        tree = ast.parse(raw)
        for node in ast.walk(tree):
            if isinstance(node, ast.Raise) and node.exc is not None:
                exc = node.exc
                name = getattr(exc, "id", None) or getattr(
                    getattr(exc, "func", None), "id", "")
                if name == "NotImplementedError":
                    raises += 1
    except SyntaxError:
        pass
    if not hits and not raises:
        return {}
    return {"file": str(path.relative_to(ROOT)), "todo_comments": len(hits),
            "not_implemented_raises": raises,
            "sample": [h[1].strip()[:100] for h in hits[:3]]}


def main() -> int:
    found: list[dict] = []
    scanned = 0
    for d in DIRS:
        base = ROOT / d if d else ROOT
        if not base.is_dir():
            continue
        for path in base.glob("*.py"):
            if SKIP & set(path.parts):
                continue
            scanned += 1
            row = marker_truth(path)
            if row:
                found.append(row)

    found.sort(key=lambda r: -(r["todo_comments"] * 2 + r["not_implemented_raises"]))
    total_comments = sum(r["todo_comments"] for r in found)
    total_raises = sum(r["not_implemented_raises"] for r in found)
    OUT.write_text(json.dumps({"scanned": scanned, "files": len(found),
                               "todo_comments": total_comments,
                               "not_implemented_raises": total_raises,
                               "rows": found}, indent=1), encoding="utf-8")

    print(f"scanned {scanned} python files")
    print(f"files with real TODO/FIXME comments : {len(found)}")
    print(f"TODO/FIXME comment count            : {total_comments}")
    print(f"raise NotImplementedError sites     : {total_raises}")
    print()
    print(f"{'file':56} {'todoc':>6} {'notimpl':>8}")
    for row in found[:20]:
        print(f"{row['file'][:56]:56} {row['todo_comments']:>6} "
              f"{row['not_implemented_raises']:>8}")
    if found:
        print("\nexamples:")
        for row in found[:5]:
            for s in row["sample"][:2]:
                print(f"  {row['file']}: {s}")
    print(f"\njson -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

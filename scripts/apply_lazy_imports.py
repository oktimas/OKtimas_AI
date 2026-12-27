"""One-shot: heavy registry imports ko lazy bindings me badlo.

`from brain.autogen_integration import (a, b, c)` jaisi lines ko:

    (a, b, c) = _safe_import.lazy_bind("brain.autogen_integration", ("a", "b", "c"))

me convert karta hai. Iska matlab: module sirf pehli call par import hoga,
registry ka cold start tez, aur import fail ho to wahi honest stub jawab.

Usage:
    python scripts/apply_lazy_imports.py --list a,b,c --dry-run
    python scripts/apply_lazy_imports.py --list a,b,c
"""
from __future__ import annotations

import ast
import sys

TARGET = "brain/tool_registry.py"
MARK = "_safe_import.lazy_bind"


def module_level_imports(tree: ast.Module) -> dict[int, ast.ImportFrom]:
    out = {}
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module:
            out[id(node)] = node
    return out


def rewrite(modules: set[str], dry_run: bool) -> int:
    src = open(TARGET, encoding="utf-8").read()
    lines = src.splitlines(keepends=True)
    tree = ast.parse(src)
    targets = [n for n in tree.body if isinstance(n, ast.ImportFrom) and n.module in modules]

    changed = 0
    # bottom-up so line numbers stay valid
    for node in sorted(targets, key=lambda n: n.lineno, reverse=True):
        attrs = [a.name for a in node.names]
        binds = [a.asname or a.name for a in node.names]
        if any(a.name == "*" for a in node.names):
            print(f"skip star-import {node.module} line {node.lineno}")
            continue
        bind_txt = ", ".join(binds)
        attr_txt = ", ".join(f'"{a}"' for a in attrs)
        if len(attrs) == 1:
            attr_txt += ","  # single name bhi tuple rahe
        # single binding: `(x,) = ...` warna x tuple ban jata hai (bug 2026-11-28)
        target_txt = f"({bind_txt},)" if len(binds) == 1 else f"({bind_txt})"
        new_line = (
            f'{target_txt} = _safe_import.lazy_bind("{node.module}", ({attr_txt}))  '
            f"# lazy: {node.module}\n"
        )
        start = node.lineno - 1
        end = node.end_lineno  # exclusive slice end (end_lineno is 1-based inclusive)
        if lines[start].lstrip().startswith("#"):
            continue
        lines[start:end] = [new_line]
        changed += 1

    if changed and not dry_run:
        backup = TARGET + ".bak"
        import os as _os

        if not _os.path.exists(backup):
            with open(backup, "w", encoding="utf-8") as fh:
                fh.write(src)
        with open(TARGET, "w", encoding="utf-8") as fh:
            fh.write("".join(lines))
        print(f"rewrote {changed} import(s); backup at {backup}")
    else:
        print(f"would rewrite {changed} import(s)")
    return changed


def main(argv: list[str]) -> int:
    if "--list" not in argv:
        print("need --list a,b,c")
        return 2
    modules = {m.strip() for m in argv[argv.index("--list") + 1].split(",") if m.strip()}
    rewrite(modules, dry_run="--dry-run" in argv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

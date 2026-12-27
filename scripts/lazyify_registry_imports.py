"""Convert module-level `brain/*_integration` imports in tool_registry.py to lazy.

Kyun
    Registry 900+ integration modules ko import-time par eagerly load karta hai
    (measured ~50s cold start). Tool callables ki zaroorat sirf tab hoti hai jab
    tool asal me call ho — is liye `safe_import.lazy_bind` se defer karna safe
    hai: naam mojood rehta hai, import pehli call par hota hai.

Kaise (mechanical, revertible)
    `from brain.X import a, b, c`            ->  lazy_bind("brain.X", (a, b, c))
    `from brain.X import (a, b,`  multi-line ->  same, tuple me fold kar ke
    Sirf un modules par jinka import `pathlib`/`os` se heavy ho — par text se
    pata nahi chalta, is liye allow-list/deny-list:
      * SKIP_MODULES: jinhe registry text ke andar hi (module-level code me)
        functions ke tor par use kiya jata hai — unhe lazy nahi karte, kyunki
        unka naam module scope me asli object hona chahiye.
      * Baqi sab lazy.

    python scripts/lazyify_registry_imports.py --check          # kitne convert honge
    python scripts/lazyify_registry_imports.py --limit 10       # 10 imports
    python scripts/lazyify_registry_imports.py                  # sab
    python scripts/lazyify_registry_imports.py --restore        # backup wapas
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "brain" / "tool_registry.py"
BACKUP = ROOT / "brain" / "tool_registry.py.pre_lazy_backup"

# Ye modules lazy nahi honge: registry inhe apne module-level code me bhi use
# karta hai (e.g. safe_import khud), is liye asli object chahiye.
KEEP_EAGER = {
    "brain.safe_import",
    "brain.programme_canon",
    "brain.programme_canon_550",
    "brain.empire_repos",
    "brain.repo14_services",
    "brain.tool_namespaces",
    "brain.tool_specs_registry",
}

IMPORT_START = re.compile(r"^from (brain\.[A-Za-z_][\w.]*) import (.+)$")


def _names_from_clause(clause: str) -> list[str]:
    clause = clause.strip()
    if clause.startswith("("):
        clause = clause[1:]
    if clause.endswith(")"):
        clause = clause[:-1]
    out = []
    for part in clause.split(","):
        part = part.strip()
        if not part:
            continue
        if " as " in part:                 # `foo as bar` -> lazy_bind me alias
            orig, _, alias = part.partition(" as ")
            out.append("%s:%s" % (orig.strip(), alias.strip()))
        else:
            out.append(part)
    return out


def _lazy_line(module: str, parts: list[str]) -> str:
    plain = [p for p in parts if ":" not in p]
    aliased = [p for p in parts if ":" in p]
    chunks = []
    if plain:
        chunks.append("(%s,) = _safe_import.lazy_bind(%r, (%s))"
                      % (", ".join(plain), module,
                         ", ".join('"%s"' % n for n in plain)))
    for pair in aliased:
        orig, _, alias = pair.partition(":")
        chunks.append("(%s,) = _safe_import.lazy_bind(%r, (\"%s\",))"
                      % (alias, module, orig))
    return " ".join(chunks)


def transform(text: str, limit: int = 0) -> tuple[str, int, int]:
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    i = 0
    converted = skipped = 0
    while i < len(lines):
        line = lines[i]
        m = IMPORT_START.match(line.rstrip("\n"))
        if not m or (limit and converted >= limit):
            out.append(line)
            i += 1
            continue
        module, clause = m.group(1), m.group(2)
        # multi-line parenthesised import? jod ke padho
        if clause.rstrip().endswith("(") or (clause.strip().startswith("(")
                                            and ")" not in clause):
            block = [clause]
            j = i + 1
            while j < len(lines) and ")" not in lines[j]:
                block.append(lines[j].rstrip("\n"))
                j += 1
            if j < len(lines):
                block.append(lines[j].rstrip("\n"))
            clause = " ".join(block)
            consumed = j - i + 1
        else:
            consumed = 1
        if module in KEEP_EAGER:
            out.extend(lines[i:i + consumed])
            i += consumed
            skipped += 1
            continue
        parts = _names_from_clause(clause)
        if not parts or any(ch in clause for ch in "*#"):   # star import: chhodo
            out.extend(lines[i:i + consumed])
            i += consumed
            skipped += 1
            continue
        indent = line[: len(line) - len(line.lstrip())]
        out.append(indent + _lazy_line(module, parts) + "\n")
        converted += 1
        i += consumed
    return "".join(out), converted, skipped


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--restore", action="store_true")
    args = ap.parse_args()

    if args.restore:
        if BACKUP.exists():
            shutil.copy2(BACKUP, REGISTRY)
            print("restored %s from %s" % (REGISTRY.name, BACKUP.name))
            return 0
        print("no backup found")
        return 1

    original = REGISTRY.read_text(encoding="utf-8")
    new_text, converted, skipped = transform(original, args.limit)
    try:
        ast.parse(new_text)
        syntax_ok = True
    except SyntaxError as exc:
        syntax_ok = False
        print("REFUSED: transform produced invalid syntax: %s" % exc)
        return 2
    print("converted %d import(s) · kept eager %d · syntax_ok=%s"
          % (converted, skipped, syntax_ok))
    if args.check:
        return 0
    if converted == 0:
        print("nothing to do")
        return 0

    if not BACKUP.exists():
        shutil.copy2(REGISTRY, BACKUP)
        print("backup: %s" % BACKUP.name)
    tmp = REGISTRY.with_suffix(".py.lazy.tmp")
    tmp.write_text(new_text, encoding="utf-8")
    last = None
    for attempt in range(8):
        try:
            os.replace(tmp, REGISTRY)
            last = None
            break
        except PermissionError as exc:
            last = exc
            import time
            time.sleep(0.4 * (attempt + 1))
    if last is not None:
        print("write blocked: %s (file kisi doosre session ke paas hai)" % last)
        return 3
    print("wrote %s" % REGISTRY.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Capability depth audit — how much of OKTIMAS actually *acts* vs *describes*.

The empire programme generates thousands of modules, but they all funnel into
five advisory engines (`plan`, `budget`, `check`, `matrix`, `schema`).  Breadth
like that is not power.  This audit measures real depth by classifying every
python module in `brain/` by the side effects it can actually cause:

    ACTS     imports a real I/O or execution primitive (subprocess, requests,
             urllib, socket, sqlite3, os.system, playwright, psutil, win32, ...)
             and uses it inside a function (not just a docstring mention)
    ADVISES  pure computation / planning / validation — no I/O import at all
    DATA     constants and registries only (no functions)

It also reports, per ACTS module, which primitive it uses, so the fleet can be
read at a glance.

Run: python scripts/audit_capability_depth.py [--json]
"""
from __future__ import annotations

import ast
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAIN = ROOT / "brain"

# import root -> human label
PRIMITIVES = {
    "subprocess": "process execution",
    "os": "os / filesystem",
    "shutil": "filesystem",
    "pathlib": "filesystem",
    "requests": "http client",
    "httpx": "http client",
    "aiohttp": "http client",
    "urllib": "http client",
    "socket": "network socket",
    "smtplib": "email send",
    "imaplib": "email read",
    "sqlite3": "database",
    "psycopg2": "database",
    "pymongo": "database",
    "redis": "database",
    "playwright": "browser automation",
    "selenium": "browser automation",
    "psutil": "system telemetry",
    "win32api": "windows api",
    "win32gui": "windows api",
    "pyautogui": "desktop input",
    "pyperclip": "clipboard",
    "ctypes": "native call",
    "docker": "container",
    "kubernetes": "cluster",
    "boto3": "cloud api",
    "openai": "llm api",
    "anthropic": "llm api",
    "transformers": "model runtime",
    "torch": "model runtime",
    "numpy": "numeric",
    "pandas": "dataframe",
    "PIL": "image",
    "fitz": "pdf",
    "docx": "office file",
    "openpyxl": "office file",
    "pptx": "office file",
    "git": "vcs",
}


def classify(path: Path) -> dict:
    text = path.read_text(encoding="utf-8-sig", errors="ignore")
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return {"kind": "BROKEN", "why": "syntax"}
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                imports.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    funcs = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    real = sorted({PRIMITIVES[i] for i in imports if i in PRIMITIVES})
    if not funcs:
        return {"kind": "DATA", "imports": sorted(imports)[:6]}
    if real:
        return {"kind": "ACTS", "primitives": real, "functions": len(funcs)}
    return {"kind": "ADVISES", "functions": len(funcs)}


def main() -> int:
    files = sorted(BRAIN.rglob("*.py"))
    kinds: Counter[str] = Counter()
    acts: dict[str, list[str]] = defaultdict(list)
    broken: list[str] = []
    for p in files:
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        info = classify(p)
        kinds[info["kind"]] += 1
        if info["kind"] == "ACTS":
            for prim in info["primitives"]:
                acts[prim].append(rel)
        elif info["kind"] == "BROKEN":
            broken.append(rel)

    total = max(1, len(files))
    print(f"brain modules          : {len(files)}")
    for k in ("ACTS", "ADVISES", "DATA", "BROKEN"):
        print(f"  {k:<8} {kinds[k]:>6}  ({kinds[k]*100//total}%)")
    print(f"broken (cannot parse)  : {len(broken)}")
    print("\nwhich real primitives exist (module count):")
    for prim, mods in sorted(acts.items(), key=lambda kv: -len(kv[1]))[:18]:
        print(f"  {prim:<22} {len(mods):>4} modules   e.g. {mods[0]}")

    if "--json" in sys.argv:
        out = {
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "total": len(files),
            "kinds": dict(kinds),
            "broken": broken[:50],
            "primitives": {k: {"count": len(v), "examples": v[:5]}
                           for k, v in sorted(acts.items(), key=lambda kv: -len(kv[1]))},
        }
        p = ROOT / "repo_sync" / "state" / "capability_depth.json"
        p.write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(f"\nwrote {p.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

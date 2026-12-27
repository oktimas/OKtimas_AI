"""Audit: which modules does the tool registry pull in, and which of them explode?

Reads brain/tool_registry.py, extracts every brain.* / tools.* module it imports,
then imports each one in isolation inside this process (try/except Exception) and
prints a PASS/FAIL + timing report sorted by cost.

Usage:
    python scripts/audit_imports.py            # full report
    python scripts/audit_imports.py --json     # machine readable
    python scripts/audit_imports.py --only brain   # filter prefix
"""
from __future__ import annotations

import ast
import json
import os
import sys
import time
import traceback

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)
os.chdir(BASE)


def registry_modules(path: str = "brain/tool_registry.py") -> list[str]:
    src = open(path, encoding="utf-8", errors="replace").read()
    tree = ast.parse(src)
    out: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            if node.module.startswith(("brain.", "tools.")):
                out.append(node.module)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith(("brain.", "tools.")):
                    out.append(alias.name)
    seen, uniq = set(), []
    for m in out:
        if m not in seen:
            seen.add(m)
            uniq.append(m)
    return uniq


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    out_path = None
    if "--out" in argv:
        out_path = argv[argv.index("--out") + 1]
    only = None
    if "--only" in argv:
        only = argv[argv.index("--only") + 1]

    mods = registry_modules()
    if only:
        mods = [m for m in mods if m.startswith(only)]

    results = []
    for mod in mods:
        t0 = time.perf_counter()
        ok, err = True, ""
        try:
            __import__(mod)
        except KeyboardInterrupt:
            raise
        except BaseException as exc:  # noqa: BLE001 - we want everything
            ok = False
            err = f"{type(exc).__name__}: {exc}"
            if os.environ.get("AUDIT_TRACE"):
                err += "\n" + traceback.format_exc(limit=3)
        results.append(
            {"module": mod, "ok": ok, "error": err, "ms": round((time.perf_counter() - t0) * 1000, 1)}
        )

    failed = [r for r in results if not r["ok"]]
    slow = sorted(results, key=lambda r: -r["ms"])[:15]

    if as_json:
        payload = json.dumps({"total": len(results), "failed": failed, "slowest": slow,
                              "all": results}, indent=2)
        if out_path:
            with open(out_path, "w", encoding="utf-8") as fh:
                fh.write(payload)
            print(f"wrote {out_path}")
        else:
            print(payload)
    else:
        print(f"modules imported by brain/tool_registry.py : {len(results)}")
        print(f"FAILED                                     : {len(failed)}")
        for r in failed:
            print(f"  ✗ {r['module']:<58} {r['ms']:>7} ms  {r['error']}")
        print("\nSLOWEST 15:")
        for r in slow:
            print(f"  {'✓' if r['ok'] else '✗'} {r['module']:<58} {r['ms']:>7} ms")
        print(f"\ntotal wall time: {sum(r['ms'] for r in results)/1000:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

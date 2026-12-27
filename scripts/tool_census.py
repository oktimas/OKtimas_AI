"""OKTIMAS TOOL CENSUS — 546 "tools" me se asli me kitne kaam karte hain?

Har tool ko classify karta hai:
  OK            — function asli hai, params signature se match karte hain
  UNAVAILABLE   — uska module import nahi ho saka (stub)
  BAD_SIGNATURE — declared params function accept nahi karta (call par error)
  NOT_CALLABLE  — registry me kuch aur (string/None) para hai
  UNKNOWN       — kuch samajh nahi aaya

Aur cross-checks:
  - duplicate tool names
  - empty description / zero params
  - tools per source module (kaunse module sab se zyada tools de rahe hain)
  - unavailable modules ki list

Usage:
    python scripts/tool_census.py                 # summary + top problems
    python scripts/tool_census.py --json out.json
    python scripts/tool_census.py --md docs/TOOL_CENSUS.md
"""
from __future__ import annotations

import importlib
import inspect
import json
import os
import sys
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)
os.chdir(BASE)


def classify(name: str, spec: dict) -> dict:
    from brain.safe_import import LazyCallable

    row = {"tool": name, "status": "UNKNOWN", "module": "", "reason": "",
           "params": list(spec.get("params") or []), "desc_len": len(spec.get("desc") or "")}
    fn = spec.get("func")
    if fn is None or not callable(fn):
        row["status"] = "NOT_CALLABLE"
        row["reason"] = f"func is {type(fn).__name__}"
        return row

    module = ""
    target = fn
    if isinstance(fn, LazyCallable):
        module = fn._module
        try:
            target = fn._resolve()
        except Exception as exc:  # noqa: BLE001
            row["module"] = module
            row["status"] = "UNAVAILABLE"
            row["reason"] = f"lazy resolve failed: {type(exc).__name__}: {exc}"
            return row
    if getattr(target, "_oktimas_stub", False):
        row["module"] = getattr(target, "_oktimas_module", module)
        row["status"] = "UNAVAILABLE"
        row["reason"] = "module import failed (stub)"
        return row

    row["module"] = module or getattr(target, "__module__", "") or ""
    try:
        sig = inspect.signature(target)
    except (TypeError, ValueError) as exc:
        row["status"] = "BAD_SIGNATURE"
        row["reason"] = f"signature unavailable: {exc}"
        return row

    accepted = set()
    has_kwargs = False
    for p in sig.parameters.values():
        if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY):
            accepted.add(p.name)
        elif p.kind == p.VAR_KEYWORD:
            has_kwargs = True

    declared = set(row["params"])
    if declared and not has_kwargs:
        extra = declared - accepted
        if extra:
            row["status"] = "BAD_SIGNATURE"
            row["reason"] = "tool params not accepted by function: " + ", ".join(sorted(extra))
            return row

    required = [p.name for p in sig.parameters.values()
                if p.default is p.empty and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)]
    missing_required = [r for r in required if r not in declared]
    if missing_required:
        row["status"] = "BAD_SIGNATURE"
        row["reason"] = "required args not exposed as tool params: " + ", ".join(missing_required)
        return row

    row["status"] = "OK"
    return row


def main(argv: list[str]) -> int:
    from brain.tool_registry import TOOLS
    from brain.safe_import import failures

    rows = [classify(name, spec) for name, spec in TOOLS.items()]

    # Module-level truth: har tool module ko asli import karke dekho (startup
    # preload ab sirf module-level imports karta hai, is liye ledger adhoora ho sakta hai).
    probe_fail: dict[str, str] = {}
    for mod in sorted({r["module"] for r in rows if r["module"]}):
        if not (mod.startswith("brain.") or mod.startswith("tools.")):
            continue
        try:
            importlib.import_module(mod)
        except KeyboardInterrupt:
            raise
        except BaseException as exc:  # noqa: BLE001
            probe_fail[mod] = f"{type(exc).__name__}: {exc}"
    for r in rows:
        if r["module"] in probe_fail and r["status"] == "OK":
            r["status"] = "UNAVAILABLE"
            r["reason"] = "module probe failed: " + probe_fail[r["module"]][:160]

    status = Counter(r["status"] for r in rows)
    modules = Counter(r["module"] for r in rows if r["module"])
    bad = [r for r in rows if r["status"] != "OK"]
    no_desc = [r for r in rows if r["desc_len"] == 0]
    no_params = [r for r in rows if not r["params"]]
    unavailable_modules = sorted({f.module for f in failures()})

    summary = {
        "total": len(rows),
        "status": dict(status),
        "unavailable_modules": unavailable_modules,
        "probe_failed_modules": probe_fail,
        "no_description": len(no_desc),
        "no_params": len(no_params),
        "top_modules": modules.most_common(15),
        "problems": bad,
        "tools": rows,
    }

    out = argv[argv.index("--json") + 1] if "--json" in argv else None
    md = argv[argv.index("--md") + 1] if "--md" in argv else None
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=1, ensure_ascii=False)

    print(f"total tools      : {summary['total']}")
    for k, v in status.most_common():
        print(f"  {k:<14}: {v}")
    print(f"no description   : {len(no_desc)}")
    print(f"no params        : {len(no_params)}")
    print(f"unavailable mods : {len(unavailable_modules)}")
    if bad:
        print("\nPROBLEMS (pehle 25):")
        for r in bad[:25]:
            print(f"  ✗ {r['tool']:<32} {r['status']:<13} {r['reason'][:90]}")
    print("\nTOP SOURCE MODULES:")
    for mod, n in modules.most_common(10):
        print(f"  {n:4} {mod}")

    if md:
        with open(md, "w", encoding="utf-8") as fh:
            fh.write("# OKTIMAS TOOL CENSUS\n\n")
            fh.write(f"- total: **{summary['total']}**\n")
            for k, v in status.most_common():
                fh.write(f"- {k}: **{v}**\n")
            fh.write(f"- no description: {len(no_desc)}\n- no params: {len(no_params)}\n")
            fh.write("\n## Unavailable modules\n\n")
            for m in unavailable_modules:
                fh.write(f"- `{m}`\n")
            fh.write("\n## Problems\n\n| tool | status | reason |\n|---|---|---|\n")
            for r in bad:
                fh.write(f"| `{r['tool']}` | {r['status']} | {r['reason'][:160]} |\n")
        print(f"\nwrote {md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

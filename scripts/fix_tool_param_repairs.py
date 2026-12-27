# -*- coding: utf-8 -*-
"""Tool param repair — registry ke BAD_SIGNATURE tools ko theek karta hai.

Misaal: `firefly_create_account` ka func `account` maangta hai magar registry
ne param declare nahi kiya → tool call par TypeError. Ye script har tool ka
signature inspect karke:

  * jo declared params function accept nahi karta -> hata deta hai
  * jo required args expose nahi hue -> params me add karta hai

Output: data/tool_param_repairs.json  (registry import par sirf ye 20-30
entries apply hoti hain — poori 25k scan startup par nahi).

Usage:
    python scripts/fix_tool_param_repairs.py          # dry-run report
    python scripts/fix_tool_param_repairs.py --write  # file likho
"""
from __future__ import annotations

import inspect
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

OUT = os.path.join(BASE, "data", "tool_param_repairs.json")


def _real_fn(fn):
    """LazyCallable/stub ko resolve karo — warna signature generic (*args) aata hai."""
    if getattr(fn, "_oktimas_stub", False):
        return None
    resolve = getattr(fn, "_resolve", None)
    if callable(resolve):
        try:
            return resolve()
        except Exception:  # noqa: BLE001
            return None
    return fn


def analyse(tools: dict) -> tuple[dict, list[dict]]:
    repairs: dict = {}
    problems: list[dict] = []
    for name, spec in tools.items():
        fn = _real_fn(spec.get("func"))
        if not callable(fn):
            continue
        try:
            sig = inspect.signature(fn)
        except (TypeError, ValueError):
            continue
        accepted, required = [], []
        has_kwargs = False
        for p in sig.parameters.values():
            if p.kind == p.VAR_KEYWORD:
                has_kwargs = True
                continue
            if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY):
                accepted.append(p.name)
                if p.default is p.empty:
                    required.append(p.name)
        declared = list(spec.get("params") or [])
        # **kwargs wale functions koi bhi named param le lete hain — unke
        # declared params ko "extra" mat samjho (warna tool toot jata hai).
        extra = [] if has_kwargs else [p for p in declared if p not in accepted]
        missing = [p for p in required if p not in declared]
        if not extra and not missing:
            continue
        new = [p for p in declared if p in accepted] + [p for p in missing if p not in declared]
        if has_kwargs:
            new = declared + [p for p in missing if p not in declared]
        repairs[name] = {"old": declared, "new": new,
                         "removed": extra, "added": missing,
                         "module": getattr(fn, "__module__", "")}
        problems.append({"tool": name, "removed": extra, "added": missing})
    return repairs, problems


def main(argv: list[str]) -> int:
    from brain.tool_registry import TOOLS

    repairs, problems = analyse(TOOLS)
    print(f"tools: {len(TOOLS)} | repairs needed: {len(repairs)}")
    for p in problems[:30]:
        print(f"  {p['tool']:<34} -{p['removed']} +{p['added']}")
    if "--write" in argv:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", encoding="utf-8") as fh:
            json.dump({"generated": "2026-12-18", "repairs": repairs}, fh,
                      indent=1, ensure_ascii=False)
        print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Inspect the tools the census flags BAD_SIGNATURE and show exactly what to fix.

Read-only.  Prints, per tool: registry module path, declared params, and the real
function signature.

Run: python scripts/inspect_bad_signatures.py
"""
from __future__ import annotations

import importlib
import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def resolve(fn):
    if hasattr(fn, "_resolve"):
        try:
            return fn._resolve()
        except Exception as exc:  # noqa: BLE001
            return exc
    return fn


def main() -> int:
    from brain.tool_registry import TOOLS

    bad = []
    for name, spec in TOOLS.items():
        fn = spec.get("func")
        target = resolve(fn)
        if isinstance(target, Exception):
            bad.append((name, spec, "resolve failed: %s" % target))
            continue
        try:
            sig = inspect.signature(target)
        except (TypeError, ValueError):
            bad.append((name, spec, "no signature"))
            continue
        accepted = [p.name for p in sig.parameters.values()
                    if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)]
        has_kwargs = any(p.kind == p.VAR_KEYWORD for p in sig.parameters.values())
        required = [p.name for p in sig.parameters.values()
                    if p.default is p.empty and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)]
        declared = list(spec.get("params") or [])
        extra = [p for p in declared if p not in accepted]
        missing = [r for r in required if r not in declared]
        if (extra and not has_kwargs) or missing:
            bad.append((name, spec, "declared=%s accepted=%s required=%s extra=%s missing=%s kwargs=%s"
                        % (declared, accepted, required, extra, missing, has_kwargs)))

    print("BAD_SIGNATURE tools: %d" % len(bad))
    for name, spec, why in bad:
        fn = spec.get("func")
        mod = getattr(fn, "_module", None) or getattr(resolve(fn), "__module__", "")
        qual = getattr(resolve(fn), "__qualname__", "")
        print("\n%-32s %s.%s" % (name, mod, qual))
        print("   %s" % why)
        print("   desc: %s" % (str(spec.get("desc", ""))[:150]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Measure where the startup budget actually goes.

The health gate prints `startup 53.7s > soft target 45.0s`. This script splits that
number into the parts that matter, so an optimisation targets a real cost:

  1. `import brain`            — the package __init__
  2. building TOOLS            — brain.tool_registry import + dict construction
  3. importing every integration module (the price of "0 unavailable")

Run: python scripts/startup_profile.py
"""
from __future__ import annotations

import importlib
import os
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
os.chdir(BASE)


def timed(label: str, fn):
    start = time.perf_counter()
    value = fn()
    elapsed = time.perf_counter() - start
    print("%-34s %7.2fs" % (label, elapsed), flush=True)
    return value, elapsed


def main() -> int:
    print("python", sys.version.split()[0])
    (brain, t_brain) = timed("import brain", lambda: importlib.import_module("brain"))
    (registry, t_reg) = timed("import brain.tool_registry",
                              lambda: importlib.import_module("brain.tool_registry"))
    tools = getattr(registry, "TOOLS", {})
    print("%-34s %7d tools" % ("registry size", len(tools)))

    (empire, t_emp) = timed("import brain.empire_repos",
                            lambda: importlib.import_module("brain.empire_repos"))
    specs = empire.specs()
    print("%-34s %7d rows" % ("empire specs", len(specs)))

    # the expensive part of "0 unavailable": import every module named in the specs
    slow: list[tuple[float, str]] = []
    start = time.perf_counter()
    ok = fail = 0
    for spec in specs:
        module_name = empire.module_of(spec)
        t0 = time.perf_counter()
        try:
            importlib.import_module(module_name)
            ok += 1
        except Exception:
            fail += 1
        slow.append((time.perf_counter() - t0, module_name))
    total = time.perf_counter() - start
    print("%-34s %7.2fs" % ("import all empire modules", total))
    print("%-34s %7d ok / %d failed" % ("empire module imports", ok, fail))
    slow.sort(reverse=True)
    print("\nslowest 10 empire modules:")
    for seconds, name in slow[:10]:
        print("   %6.3fs  %s" % (seconds, name))

    print("\nTOTAL measured: %.2fs (brain %.2f + registry %.2f + empire %.2f + modules %.2f)"
          % (t_brain + t_reg + t_emp + total, t_brain, t_reg, t_emp, total))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
#!/usr/bin/env python3
"""Measure import cost of the heavy tool modules and the whole registry.

Read-only.  Each import runs in its own subprocess so one does not warm another.

Run: python scripts/measure_import_cost.py [--full]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable

TARGETS = [
    "tools.okt_cursor",
    "tools.quantstats_tool",
    "tools.ccxt_tool",
    "tools.backtrader_tool",
    "brain.tool_registry",
]


def timed(module: str) -> tuple[float, str]:
    code = ("import time\n"
            "t = time.perf_counter()\n"
            f"import {module}\n"
            "print('{:.2f}'.format(time.perf_counter() - t))")
    proc = subprocess.run([PY, "-c", code], cwd=str(ROOT), capture_output=True, text=True)
    out = (proc.stdout or "").strip().splitlines()
    if proc.returncode != 0 or not out:
        tail = (proc.stderr or "").strip().splitlines()[-1:] or ["?"]
        return -1.0, "FAIL: " + tail[0][:160]
    return float(out[-1]), "ok"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    targets = TARGETS if args.full else TARGETS[:4]
    for module in targets:
        seconds, note = timed(module)
        print("%-28s %8.2fs  %s" % (module, seconds, note))
    return 0


if __name__ == "__main__":
    sys.exit(main())

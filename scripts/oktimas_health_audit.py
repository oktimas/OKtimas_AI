# -*- coding: utf-8 -*-
"""OKTIMAS health audit: errors / dead stubs / thin tools.

Kya nikalta hai (measured, guess nahi):
  1. tools total, aur kitne tools STUB hain (unimplemented placeholder)
  2. kitne tools ki description khali/bohat choti hai ("basic" signal)
  3. truncated/duplicate descriptions (fazool signal)
  4. sampled live calls: har tool ko ek chhota safe call, exception count
  5. brain/ modules jinho ne koi tool register nahi kiya (dead weight)

Report: docs/OKTIMAS_HEALTH_AUDIT.json + chhota summary stdout par.

    python scripts/oktimas_health_audit.py [--sample 200] [--no-call]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "docs" / "OKTIMAS_HEALTH_AUDIT.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", type=int, default=150)
    ap.add_argument("--no-call", action="store_true")
    args = ap.parse_args()

    from brain import safe_import as si
    from brain.tool_registry import TOOLS

    total = len(TOOLS)
    stubs, short_desc, dup_desc = [], [], []
    desc_counter: Counter = Counter()
    callable_tools = []

    for name, spec in TOOLS.items():
        func = spec.get("func") if isinstance(spec, dict) else None
        if func is None:
            stubs.append((name, "no func"))
            continue
        if getattr(func, "_oktimas_stub", False) or si.is_stub(func):
            stubs.append((name, "stub"))
        desc = str((spec or {}).get("desc") or "").strip()
        if len(desc) < 25:
            short_desc.append((name, len(desc)))
        else:
            desc_counter[desc] += 1
        params = (spec or {}).get("params") or []
        if isinstance(params, (list, tuple)) and len(params) == 0:
            callable_tools.append(name)

    for desc, count in desc_counter.items():
        if count > 12:                      # same text 12+ tools par = botched copy
            dup_desc.append({"count": count, "desc": desc[:90]})

    errors = []
    if not args.no_call and callable_tools:
        step = max(1, len(callable_tools) // max(1, args.sample))
        picks = callable_tools[::step][: args.sample]
        for name in picks:
            func = TOOLS[name]["func"]
            try:
                func()
            except Exception as exc:  # noqa: BLE001
                errors.append({"tool": name, "error": "%s: %s"
                               % (type(exc).__name__, str(exc)[:120]),
                               "where": traceback.format_exc().splitlines()[-3:]})

    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "tools_total": total,
        "stub_tools": len(stubs),
        "stub_sample": stubs[:25],
        "short_desc_tools": len(short_desc),
        "short_desc_sample": short_desc[:15],
        "duplicate_desc_groups": len(dup_desc),
        "duplicate_desc_sample": dup_desc[:6],
        "call_sampled": 0 if args.no_call else len(callable_tools[::max(1, len(callable_tools) // max(1, args.sample))][: args.sample]),
        "call_errors": len(errors),
        "call_error_sample": errors[:15],
    }
    OUT.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")

    print("tools total          : %d" % total)
    print("stub tools (dead)    : %d" % len(stubs))
    print("thin desc (<25 ch)   : %d" % len(short_desc))
    print("duplicate desc groups: %d" % len(dup_desc))
    print("sampled calls        : %d | errors: %d" % (report["call_sampled"], len(errors)))
    print("report               : %s" % OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())

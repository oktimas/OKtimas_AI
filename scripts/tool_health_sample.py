# -*- coding: utf-8 -*-
"""Sample tool health: call many registered tools with no arguments.

Depth check for the 26k tool registry: a tool that raises on a no-arg call is
not a usable capability. Reports ok / error / timeout counts and the top error
signatures, so "26k tools" ka asli matlab pata chale.

Usage: python scripts/tool_health_sample.py [--step 100] [--timeout 8]
Output: docs/TOOL_HEALTH.md + brain/data/tool_health.json
"""
import json
import os
import sys
import threading
import time
import traceback
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

OUT_MD = os.path.join(ROOT, "docs", "TOOL_HEALTH.md")
OUT_JSON = os.path.join(ROOT, "brain", "data", "tool_health.json")


def call_with_timeout(fn, timeout):
    box = {}

    def runner():
        try:
            box["result"] = fn()
            box["ok"] = True
        except Exception as exc:  # noqa: BLE001
            box["ok"] = False
            box["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:160])

    th = threading.Thread(target=runner, daemon=True)
    th.start()
    th.join(timeout)
    if th.is_alive():
        return {"ok": False, "error": "timeout>%ss" % timeout}
    return box


def main():
    step = 100
    timeout = 8
    args = sys.argv[1:]
    if "--step" in args:
        step = int(args[args.index("--step") + 1])
    if "--timeout" in args:
        timeout = int(args[args.index("--timeout") + 1])

    t0 = time.time()
    from brain.tool_registry import TOOLS
    names = sorted(TOOLS)
    sample = names[::max(1, step)]
    print("tools=%d sample=%d (step %d)" % (len(names), len(sample), step), flush=True)

    results = []
    ok = 0
    errors = Counter()
    for i, name in enumerate(sample, 1):
        fn = (TOOLS[name] or {}).get("func")
        if not callable(fn):
            results.append({"tool": name, "ok": False, "error": "not callable"})
            errors["not callable"] += 1
            continue
        res = call_with_timeout(fn, timeout)
        results.append({"tool": name, "ok": res.get("ok", False),
                        "error": res.get("error", "")})
        if res.get("ok"):
            ok += 1
        else:
            errors[res.get("error", "?")] += 1
        if i % 25 == 0:
            print("  %d/%d ok=%d" % (i, len(sample), ok), flush=True)

    total = len(sample)
    report = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
              "tools_total": len(names), "sample": total, "ok": ok,
              "failed": total - ok,
              "ok_pct": round(100.0 * ok / max(1, total), 1),
              "top_errors": errors.most_common(15),
              "results": results,
              "seconds": round(time.time() - t0, 1)}
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)

    lines = ["# TOOL HEALTH — %s" % report["generated"], "",
             "| metric | value |", "|---|---|",
             "| registered tools | %d |" % len(names),
             "| sampled | %d |" % total,
             "| ok | **%d (%.1f%%)** |" % (ok, report["ok_pct"]),
             "| failed | %d |" % (total - ok), "",
             "## Top failure signatures", "", "| count | error |", "|---|---|"]
    for err, n in errors.most_common(15):
        lines.append("| %d | %s |" % (n, str(err).replace("|", "/")[:120]))
    lines += ["", "Full per-tool list: `brain/data/tool_health.json`", ""]
    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("ok=%d/%d (%.1f%%)  wrote %s" % (ok, total, report["ok_pct"], OUT_MD))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

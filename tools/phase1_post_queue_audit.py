# -*- coding: utf-8 -*-
"""Phase 1.1 — Post-queue audit: 10% random sample of tool_registry entries.

Checks per audited tool (against the REAL registry schema: desc/func/params):
  1. desc present and meaningful (>= 20 chars)
  2. func callable
  3. params list present
  4. func actually executes without exception (smoke: call with empty args)

Output: docs/PHASE1_AUDIT_REPORT.md + honest PASS/FIX counts.
Zero-LLM, zero-network, idempotent.
"""
from __future__ import annotations
import os, sys, json, random, datetime, io, contextlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain.tool_registry import TOOLS  # noqa: E402

SAMPLE_RATE = 0.10
SEED = 20261124


def audit_one(name: str, meta: dict) -> dict:
    res = {"tool": name, "checks": {}, "ok": True}
    # 1. desc meaningful
    desc = meta.get("desc") or ""
    if len(str(desc).strip()) >= 20:
        res["checks"]["desc"] = "PASS"
    else:
        res["checks"]["desc"] = "FIX"
        res["ok"] = False
    # 2. func callable
    if callable(meta.get("func")):
        res["checks"]["func"] = "PASS"
    else:
        res["checks"]["func"] = "FIX"
        res["ok"] = False
        return res  # can't smoke-test non-callable
    # 3. params list
    if isinstance(meta.get("params"), list):
        res["checks"]["params"] = "PASS"
    else:
        res["checks"]["params"] = "FIX"
        res["ok"] = False
    # 4. smoke call (safe: empty string arg, swallow output, catch errors)
    try:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            try:
                meta["func"]("")
            except TypeError:
                meta["func"]()
        res["checks"]["smoke"] = "PASS"
    except Exception as e:
        res["checks"]["smoke"] = f"FAIL({type(e).__name__})"
        res["ok"] = False
    return res


def main() -> dict:
    names = sorted(TOOLS)
    rnd = random.Random(SEED)
    sample = rnd.sample(names, max(1, int(len(names) * SAMPLE_RATE)))
    results = [audit_one(n, TOOLS[n]) for n in sample]
    passed = sum(1 for r in results if r["ok"])
    failed = [r for r in results if not r["ok"]]

    report = {
        "date": datetime.date.today().isoformat(),
        "registry_size": len(TOOLS),
        "sample_size": len(sample),
        "sample_rate": SAMPLE_RATE,
        "seed": SEED,
        "passed": passed,
        "failed": len(failed),
        "failures": failed,
    }
    out = os.path.join(ROOT, "docs", "PHASE1_AUDIT_REPORT.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# Phase 1.1 — Post-Queue Audit ({report['date']})\n\n")
        f.write(f"- Registry size: **{report['registry_size']}** tools\n")
        f.write(f"- Sample: **{report['sample_size']}** (10%, seed={SEED})\n")
        f.write(f"- Passed: **{passed}** | Failed: **{len(failed)}**\n\n")
        f.write("## Failures (honest)\n\n")
        if failed:
            for r in failed:
                bad = ", ".join(k for k, v in r["checks"].items() if v not in ("PASS", "N/A"))
                f.write(f"- `{r['tool']}` — {bad}\n")
        else:
            f.write("- None. All sampled tools clean.\n")
        f.write("\n## Sampled tools\n\n")
        for r in results:
            f.write(f"- `{r['tool']}`: {json.dumps(r['checks'])}\n")
    return report


if __name__ == "__main__":
    r = main()
    print(f"Audit: {r['sample_size']}/{r['registry_size']} sampled — PASS={r['passed']} FAIL={r['failed']}")
    for f_ in r["failures"][:15]:
        print("  FIX:", f_["tool"], f_["checks"])

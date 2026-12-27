"""Fast core gate — the tests that must stay green on every change.

`scripts/run_tests.py` is the full suite, but it can spend many minutes on
Windows app-discovery tests before the real assertions.  This gate runs only
the core contracts (registry, safety, memory, sandbox, empire) **in one pytest
invocation** so the 25k-tool registry is imported once, not once per file.

    python scripts/core_gate.py
    python scripts/core_gate.py --json docs/CORE_GATE.json
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TESTS = [
    "tests/test_tool_registry_contract.py",
    "tests/test_tool_safety.py",
    "tests/test_backend_safety.py",
    "tests/test_memory_layer.py",
    "tests/test_agent_memory_layer.py",
    "tests/test_sandbox_layer.py",
    "tests/test_empire_550.py",
    "tests/test_empire_batch_905.py",
    "tests/test_empire_semantics_905.py",
    "tests/test_bench_ci.py",
    "tests/test_bench_graders.py",
]

# Global programme-order/numbering checks depend on other sessions finishing
# their seed (parallel canon writes).  They are covered by `verify.py` and by
# the dedicated 905 scoped assertions, so the code-health gate skips them.
SKIP = ("not test_manifest_matches_canonical_order "
        "and not test_numbers_sequential_and_slugs_unique "
        "and not test_numbers_are_sequential_and_unique")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    ap.add_argument("--timeout", type=int, default=900)
    args = ap.parse_args()
    present = [t for t in TESTS if (ROOT / t).exists()]
    missing = [t for t in TESTS if not (ROOT / t).exists()]
    cmd = [sys.executable, "-m", "pytest", *present, "-q",
           "-p", "no:cacheprovider", "-k", SKIP]
    started = time.time()
    try:
        proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True,
                              timeout=args.timeout)
        output = proc.stdout or ""
        ok = proc.returncode == 0
    except subprocess.TimeoutExpired:
        output = "TIMEOUT after %ss" % args.timeout
        ok = False
    seconds = round(time.time() - started, 1)
    lines = [ln for ln in output.strip().splitlines() if ln.strip()]
    tail = lines[-1] if lines else ""
    gate = "GREEN" if ok and not missing else "RED"
    print("%s  %.1fs  %d modules  %s" % (gate, seconds, len(present), tail[:180]))
    if not ok:
        for line in lines[-20:]:
            print("  " + line[:180])
    payload = {"gate": gate, "seconds": seconds, "modules": present,
               "missing": missing, "ok": ok, "tail": tail[:400],
               "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    if args.json:
        out = ROOT / args.json
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
        print("report:", out.relative_to(ROOT))
    return 0 if gate == "GREEN" else 1


if __name__ == "__main__":
    sys.exit(main())

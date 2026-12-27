"""Group the regression log's failures by test module — evidence, not opinion.

Reads `run_tests_out/650j_regression.log`, extracts every `ERROR:` / `FAIL:`
header, and answers one question: does any failing test touch batch 650j, the
manifest, programme_canon, or the registry?

Run: python scripts/analyse_regression_log.py
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "run_tests_out" / "650j_regression.log"

HEADER = re.compile(r"^(ERROR|FAIL):\s+(\S+)\s+\(([^)]+)\)")
MINE = ("650j", "empire_specs", "programme_canon", "empire_repos", "user_batch")


def main() -> int:
    text = LOG.read_text(encoding="utf-8", errors="ignore")
    hits = []
    for line in text.splitlines():
        m = HEADER.match(line.strip())
        if m:
            hits.append((m.group(1), m.group(2), m.group(3)))

    print(f"log size: {LOG.stat().st_size} bytes")
    print(f"parsed failure headers: {len(hits)}")

    # module = the test file (strip the tests. prefix and the method name)
    by_module = Counter(h[2].rsplit(".", 1)[0] if "." in h[2] else h[2] for h in hits)
    print("\ntop modules by failure count:")
    for mod, n in by_module.most_common(20):
        print(f"  {n:4d}  {mod}")

    mine = [h for h in hits if any(k in h[2].lower() or k in h[1].lower() for k in MINE)]
    print(f"\nfailures whose test id touches 650j/manifest/canon/registry: {len(mine)}")
    for kind, test, where in mine[:30]:
        print(f"  {kind} {test} ({where})")

    # what do the tracebacks say
    tb = Counter(re.findall(r"^(\w*Error|\w*Exception):", text, re.M))
    print("\ntraceback exception types:")
    for k, v in tb.most_common(12):
        print(f"  {v:4d}  {k}")

    missing = re.findall(r"^FileNotFoundError: \[WinError 2\][^\n]*", text, re.M)
    print(f"\nFileNotFoundError samples: {len(missing)}")
    for line in missing[:8]:
        print("  ", line[:150])
    return 0


if __name__ == "__main__":
    sys.exit(main())

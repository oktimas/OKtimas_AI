"""Report where `import brain.tool_registry` spends its time (reusable).

Runs the import in a fresh subprocess with `-X importtime`, then aggregates:
  * total and per-top-level-package cost,
  * the slowest single modules,
  * the brain integration modules that pull in the heaviest third-party trees.

Usage:
    python scripts/importtime_report.py                 # default: tool_registry
    python scripts/importtime_report.py --module brain  # profile another import
    python scripts/importtime_report.py --top 25
"""
from __future__ import annotations

import argparse
import collections
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def _parse(text: str) -> list[tuple[int, int, str]]:
    rows = []
    for line in text.splitlines():
        if "|" not in line or "import time" not in line:
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 3:
            continue
        left = parts[0].replace("import time:", "").strip()
        try:
            rows.append((int(left), int(parts[1]), parts[2]))
        except ValueError:
            continue
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="brain.tool_registry")
    ap.add_argument("--top", type=int, default=15)
    args = ap.parse_args()

    with tempfile.NamedTemporaryFile("w+", suffix=".log", delete=False,
                                     encoding="utf-8") as handle:
        log_path = handle.name
    proc = subprocess.run(
        [sys.executable, "-X", "importtime", "-c",
         "import %s" % args.module],
        cwd=str(BASE), capture_output=True, text=True, errors="replace")
    # importtime writes to stderr; on Windows it is the same stream we captured
    rows = _parse(proc.stderr or "")

    if not rows:
        print("no importtime output captured")
        return 2
    total = max(r[1] for r in rows) / 1e6
    print("import target      : %s" % args.module)
    print("modules imported   : %d" % len(rows))
    print("cumulative total   : %.2fs" % total)
    print("sum of self times  : %.2fs" % (sum(r[0] for r in rows) / 1e6))
    print()

    per_package: dict[str, float] = collections.defaultdict(float)
    for self_us, _cum, name in rows:
        top = name.split(".")[0] or "?"
        per_package[top] += self_us / 1e6
    print("slowest top-level packages (self time):")
    for name, seconds in sorted(per_package.items(), key=lambda kv: -kv[1])[:args.top]:
        print("  %7.3fs  %s" % (seconds, name))
    print()

    print("slowest modules (self time):")
    for self_us, cum_us, name in sorted(rows, reverse=True)[:args.top]:
        print("  %7.3fs self | %8.3fs cum | %s" % (self_us / 1e6, cum_us / 1e6,
                                                   name[:64]))
    print()

    brain_rows = [r for r in rows if r[2].startswith("brain.")]
    print("slowest brain.* modules (self time):")
    for self_us, cum_us, name in sorted(brain_rows, reverse=True)[:args.top]:
        print("  %7.3fs self | %8.3fs cum | %s" % (self_us / 1e6, cum_us / 1e6,
                                                   name[:64]))
    print("\n(log kept at %s)" % Path(log_path).name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
"""Registry/reference check for the 8 quarantine candidates (plain script, no quoting)."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["ag2", "benchmarks", "hive", "graph_of_thoughts", "runtime",
         "pentest_swarm_ai", "gemini_cli_i", "backtesting"]

t = (ROOT / "brain" / "tool_registry.py").read_text(encoding="utf-8", errors="ignore")
for n in NAMES:
    keys = re.findall(r'^\s*["\'](%s[a-z0-9_]*)["\']\s*:' % re.escape(n), t, re.M)
    print(f"{n:20s} registry keys: {keys[:8]}")

for pat in ["from tools import BacktestingTool", "backtesting_tool", "BacktestingTool"]:
    r = subprocess.run(["git", "-C", str(ROOT), "grep", "-n", "-F", pat, "--", "."],
                       capture_output=True, text=True)
    print(f"--- {pat} ---")
    print((r.stdout or "(none)")[:800])

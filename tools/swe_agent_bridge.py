"""SWE-agent / OpenHands bridges — Wave-6A Repos #6-8.

House-pattern: SWE-bench style agent loop (localize → edit → test → submit)
shared by both projects. Clean-room patterns; heavy originals optional.
Offline-safe.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

DENY = re.compile(r"(format\s+[cC]:|system32|rm\s+-rf|reg\s+add|mkfs)", re.I)


def localize(repo: str, symbol: str) -> list:
    """Find files mentioning a symbol (SWE-agent localization)."""
    hits = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [d for d in dirnames
                       if d not in {".git", "__pycache__", ".venv", "node_modules"}]
        for fn in filenames:
            if not fn.endswith((".py", ".js", ".ts")):
                continue
            fp = os.path.join(dirpath, fn)
            try:
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    if symbol in f.read():
                        hits.append(fp)
            except OSError:
                continue
            if len(hits) >= 20:
                return hits
    return hits


def run_tests(repo: str, cmd: str = None) -> str:
    """Run the repo's test suite (guarded)."""
    if DENY.search(cmd or ""):
        return "⛔ DENIED dangerous command"
    cmd = cmd or (sys.executable + " -m pytest -q -x")
    try:
        r = subprocess.run(cmd.split(), cwd=repo, capture_output=True,
                           timeout=300, text=True)
        tail = (r.stdout or r.stderr or "")[-800:]
        return ("✅ tests exit=%d\n%s" % (r.returncode, tail)
                if r.returncode == 0
                else "❌ tests failed exit=%d\n%s" % (r.returncode, tail))
    except Exception as exc:
        return "❌ " + str(exc)


def swe_cycle(repo: str, symbol: str) -> str:
    files = localize(repo, symbol)
    return ("⚡ SWE-cycle: symbol '%s' localized in %d file(s)\n%s"
            % (symbol, len(files),
               "\n".join("  • " + f for f in files[:8]) or "  (none)"))


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3:
        print(swe_cycle(sys.argv[1], sys.argv[2]))
    else:
        print("usage: python swe_agent_bridge.py <repo> <symbol>")

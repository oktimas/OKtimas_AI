# -*- coding: utf-8 -*-
"""Honest mission-progress snapshot (no claims without counts).

Reads: brain.tool_registry.TOOLS, docs/oktimas_repo_queue.json,
tests/ files, brain/*_integration.py + *_layer.py modules.
Writes docs/MISSION_PROGRESS.md and prints the same table.
"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

OUT = os.path.join(ROOT, "docs", "MISSION_PROGRESS.md")
QUEUE = os.path.join(ROOT, "docs", "oktimas_repo_queue.json")


def main():
    t0 = time.time()
    from brain.tool_registry import TOOLS
    tools = len(TOOLS)
    status = {}
    try:
        queue = json.load(open(QUEUE, encoding="utf-8"))
        for e in queue:
            status[str(e.get("status", "?"))] = status.get(str(e.get("status", "?")), 0) + 1
    except Exception:
        queue = []
    brain_dir = os.path.join(ROOT, "brain")
    modules = [f for f in os.listdir(brain_dir) if f.endswith(".py")]
    integrations = [f for f in modules
                    if f.endswith("_integration.py") or f.endswith("_layer.py")]
    tests = [f for f in os.listdir(os.path.join(ROOT, "tests")) if f.startswith("test_")]
    completed = sum(1 for k, v in status.items() if "DONE" in k.upper()
                    or "INTEGRATED" in k.upper())
    rows = [
        ("registered tools (TOOLS)", tools),
        ("brain python modules", len(modules)),
        ("integration/layer modules", len(integrations)),
        ("test files", len(tests)),
        ("repo queue entries", len(queue)),
        ("queue entries completed/integrated", completed),
        ("queue status breakdown", json.dumps(status, sort_keys=True)),
        ("registry import time (s)", round(time.time() - t0, 2)),
    ]
    lines = ["# MISSION PROGRESS — measured %s" % time.strftime("%Y-%m-%dT%H:%M:%S%z")]
    lines.append("")
    lines.append("| metric | value |")
    lines.append("|---|---|")
    for k, v in rows:
        lines.append("| %s | %s |" % (k, v))
    open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    for k, v in rows:
        print("%-36s %s" % (k, v))


if __name__ == "__main__":
    main()

"""Small state check: what is in the existing quarantine dirs + do our candidates exist?"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for name in ("dead_modules_2026-12-18", "batch_id_collision_2026-12-16", "audit_2026-12-18"):
    d = ROOT / "_quarantine" / name
    print(f"=== {name} ===")
    if not d.exists():
        print("  absent")
        continue
    files = [p for p in d.rglob("*") if p.is_file()]
    print(f"  files: {len(files)}")
    for p in files[:15]:
        print("   ", p.relative_to(d), p.stat().st_size)

cands = ["brain/ag2_integration.py", "brain/benchmarks_integration.py",
         "brain/gemini_cli_i_integration.py", "brain/graph_of_thoughts_integration.py",
         "brain/hive_integration.py", "brain/pentest_swarm_ai_integration.py",
         "brain/runtime_integration.py", "tools/backtesting_tool.py"]
print("\n=== candidates present? ===")
for c in cands:
    print(f"  {c:48s} {'PRESENT' if (ROOT / c).exists() else 'missing'}")

#!/usr/bin/env python3
"""One-shot status: source-archive fetch (T: 1 TB) + per-module test suite."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / "repo_sync" / "state"


def main() -> int:
    print("=== source archives (1 TB drive T:) ===")
    for drive in "TED":
        arch = Path(f"{drive}:\\OKTIMAS_REPOS\\_archives")
        if arch.is_dir():
            tars = list(arch.glob("*.tar.gz"))
            side = list(arch.glob("*.json"))
            print(f"{drive}: tar.gz={len(tars)} sidecars={len(side)}")
    hb = STATE / "supervisor_fetch.json"
    if hb.exists():
        data = json.loads(hb.read_text(encoding="utf-8"))
        prog = data.get("progress", {})
        total = sum(v.get("remaining", 0) for v in prog.values())
        print(f"supervisor: updated {data.get('updated')} | remaining {total} | "
              + " ".join(f"{k}={v.get('remaining')}" for k, v in prog.items()))
    else:
        print("supervisor: no heartbeat yet")

    print("=== per-module test suite ===")
    tp = STATE / "test_modules_progress.json"
    if tp.exists():
        data = json.loads(tp.read_text(encoding="utf-8"))
        mods = data.get("modules", {})
        passed = [v for v in mods.values() if v.get("exit") == 0]
        failed = [v for v in mods.values() if v.get("exit") != 0]
        tests = sum(v.get("tests", 0) for v in mods.values())
        total_modules = len(list((ROOT / "tests").glob("test_*.py")))
        print(f"modules: {len(mods)}/{total_modules} recorded | passed {len(passed)} "
              f"| failed {len(failed)} | tests {tests} | updated {data.get('updated')}")
        for name, v in list(mods.items()):
            if v.get("exit") != 0:
                print(f"   FAIL {name} exit={v.get('exit')} tests={v.get('tests')}")
    else:
        print("tests: no progress file yet")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

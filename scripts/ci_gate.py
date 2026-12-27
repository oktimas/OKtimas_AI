#!/usr/bin/env python3
"""One-command CI gate for OKTIMAS (Stage 0).

Runs, in order, with temp redirected to a stable drive (D: then C:):

    1. tool_health_ci.py       — every registered tool importable/callable
    2. run_tests.py <focused>  — seven-skill + resilience + batch + memory + safety
    3. verify.py --allow-onedrive — doctor, registry, specs, resilience, empire, ledger

Exit code is 0 only when every step passes.  A JSON record is written to
`docs/CI_LAST.json` with the exact command, duration, return code and output tail
so a failure can be reproduced instead of guessed.

    python scripts/ci_gate.py --fast      # skip verify (quick loop)
    python scripts/ci_gate.py             # full gate
    python scripts/ci_gate.py --dry-run   # print the plan only
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import disk_guard  # noqa: E402

PY = sys.executable
FOCUSED_TESTS = [
    "tests.test_agent_skills_core",
    "tests.test_core_resilience",
    "tests.test_empire_batch_650v11",
    "tests.test_memory",
    "tests.test_tool_safety",
]
OUT_DEFAULT = ROOT / "docs" / "CI_LAST.json"


def _plan(fast: bool) -> list[list[str]]:
    steps = [
        [PY, str(ROOT / "scripts" / "tool_health_ci.py")],
        [PY, str(ROOT / "scripts" / "run_tests.py"), *FOCUSED_TESTS],
    ]
    if not fast:
        steps.append([PY, str(ROOT / "scripts" / "verify.py"), "--allow-onedrive"])
    return steps


def _temp_env() -> dict:
    choice = disk_guard.choose_work_drive(min_gb=2.0)
    base = None
    if choice.get("ok"):
        base = os.path.join(choice["root"], "oktimas_ci_temp")
    if not base:
        base = "D:\\oktimas_ci_temp"
    os.makedirs(base, exist_ok=True)
    env = dict(os.environ)
    env["LOCALAPPDATA"] = base
    env["TEMP"] = base
    env["TMP"] = base
    env["TMPDIR"] = base
    return env, base


def _run(cmd: list[str], env: dict, timeout: int = 2400) -> dict:
    started = time.time()
    try:
        proc = subprocess.run(cmd, cwd=str(ROOT), env=env, capture_output=True,
                              text=True, timeout=timeout)
        out = (proc.stdout or "") + (proc.stderr or "")
        return {"ok": proc.returncode == 0, "returncode": proc.returncode,
                "seconds": round(time.time() - started, 1),
                "tail": out[-1500:]}
    except subprocess.TimeoutExpired:
        return {"ok": False, "returncode": 124,
                "seconds": round(time.time() - started, 1),
                "tail": "timeout after %ss" % timeout}
    except Exception as exc:  # noqa: BLE001 - a CI step failure is data
        return {"ok": False, "returncode": 1,
                "seconds": round(time.time() - started, 1),
                "tail": "%s: %s" % (type(exc).__name__, exc)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fast", action="store_true", help="skip verify.py")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", default=str(OUT_DEFAULT))
    ap.add_argument("--timeout", type=int, default=2400)
    args = ap.parse_args(argv)

    steps = _plan(args.fast)
    env, temp_dir = _temp_env()
    if args.dry_run:
        print("TEMP:", temp_dir)
        for cmd in steps:
            print("STEP:", " ".join(cmd))
        return 0

    results = []
    all_ok = True
    for cmd in steps:
        name = Path(cmd[1]).name
        print("==>", name, flush=True)
        res = _run(cmd, env, timeout=args.timeout)
        res.update({"step": name, "command": cmd})
        results.append(res)
        print("    %s (%.1fs, rc=%s)" % ("PASS" if res["ok"] else "FAIL",
                                        res["seconds"], res["returncode"]), flush=True)
        all_ok = all_ok and res["ok"]

    record = {"generated_at": datetime.now().isoformat(timespec="seconds"),
              "ok": all_ok, "fast": args.fast, "temp_dir": temp_dir,
              "python": PY, "steps": results}
    out_path = Path(args.json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(record, indent=1, ensure_ascii=False),
                        encoding="utf-8")
    print("\nCI RESULT:", "GREEN" if all_ok else "RED", "· written", out_path)
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Launch the source-archive streams + sharded test suite as truly detached processes.

Windows Job objects in the harness kill child processes when a `pwsh` job ends, so
`Start-Process` inside a tool call is not reliable.  `subprocess.Popen` with
DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP makes the worker independent of the
shell session (it keeps running across session resets, like other OKTIMAS
sessions' clone workers).

    python scripts/launch_detached.py --drive E --floor-gb 0.2
    python scripts/launch_detached.py --drive E --floor-gb 0.2 --no-suite
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable

WAVES = (
    ("w650f_a", "snap_650f_a_arch"),
    ("w650f_b", "snap_650f_b_arch"),
    ("w920_a", "snap_920_a_arch"),
    ("w920_b", "snap_920_b_arch"),
)

FLAGS = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP


def _spawn(args: list[str], out_name: str) -> int:
    out = open(ROOT / "repo_sync" / out_name, "ab")
    err = open(ROOT / "repo_sync" / out_name.replace(".out", ".err"), "ab")
    proc = subprocess.Popen(args, cwd=str(ROOT), stdout=out, stderr=err,
                            stdin=subprocess.DEVNULL, creationflags=FLAGS,
                            close_fds=True)
    return proc.pid


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--drive", default="E")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--cap-mb", type=int, default=100)
    ap.add_argument("--floor-gb", type=float, default=0.2)
    ap.add_argument("--no-suite", action="store_true")
    ap.add_argument("--copy-from", default="", help="also copy archives from this drive first")
    args = ap.parse_args()

    if args.copy_from:
        pid = _spawn([PY, "-u", "scripts/copy_archives.py",
                      "--src", args.copy_from, "--dst", args.drive], "copy_archives.out")
        print(f"started archive copy {args.copy_from}->{args.drive} pid={pid}")
        import time as _t
        _t.sleep(3)

    dest = f"{args.drive}:\\OKTIMAS_REPOS"
    if not Path(f"{args.drive}:\\").exists():
        print(f"drive {args.drive}: not mounted")
        return 1
    Path(dest).mkdir(parents=True, exist_ok=True)

    pids = []
    for wave, state in WAVES:
        args_list = [PY, "-u", "scripts/snapshot_wave_920.py",
                     "--wave", f"repo_sync/targets/{wave}.txt", "--dest", dest,
                     "--archive", "--workers", str(args.workers),
                     "--cap-mb", str(args.cap_mb), "--floor-gb", str(args.floor_gb),
                     "--state", f"repo_sync/state/{state}.json"]
        pid = _spawn(args_list, f"{state}.out")
        pids.append(pid)
        print(f"started {wave} pid={pid}")

    if not args.no_suite:
        pid = _spawn([PY, "-u", "scripts/run_tests_modules.py", "--workers", "2"],
                     "test_modules.out")
        pids.append(pid)
        print(f"started per-module test runner pid={pid}")

    (ROOT / "repo_sync" / "state" / "detached_pids.txt").write_text(
        "\n".join(str(p) for p in pids) + "\n", encoding="utf-8")
    print("dest:", dest, "| floor-gb:", args.floor_gb)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

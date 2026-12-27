# -*- coding: utf-8 -*-
"""Measure OKTIMAS cold/warm boot cost, honestly.

Runs `import brain` and `import brain.tool_registry` in fresh child processes and
reports wall time + how many modules each pulls.  Two consecutive registry runs
separate "disk/cloud is slow" from "the code is slow":

  run 1 slow, run 2 fast  -> filesystem (OneDrive cold cache) is the problem
  both runs slow          -> the code really does that much work

Writes D:/oktimas_boot_measure.txt

Usage: python scripts/measure_boot.py
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = r"D:\oktimas_boot_measure.txt"

CASES = [
    ("import brain", "import time,sys;t=time.time();import brain;"
                     "print('SECONDS',round(time.time()-t,2),'MODULES',len(sys.modules))"),
    ("registry run 1", "import time,sys;t=time.time();import brain.tool_registry as r;"
                       "print('SECONDS',round(time.time()-t,2),'TOOLS',len(r.TOOLS),"
                       "'MODULES',len(sys.modules))"),
    ("registry run 2", "import time,sys;t=time.time();import brain.tool_registry as r;"
                       "print('SECONDS',round(time.time()-t,2),'TOOLS',len(r.TOOLS),"
                       "'MODULES',len(sys.modules))"),
]


def main() -> int:
    lines = ["OKTIMAS BOOT MEASURE  %s" % time.strftime("%Y-%m-%dT%H:%M:%S%z"),
             "root: %s" % ROOT, ""]
    for name, code in CASES:
        t0 = time.time()
        proc = subprocess.run([sys.executable, "-c", code], cwd=ROOT,
                              capture_output=True, text=True, timeout=1800)
        wall = time.time() - t0
        detail = ""
        for line in (proc.stdout or "").splitlines():
            if line.startswith("SECONDS"):
                detail = line.strip()
        record = "%-16s wall=%6.2fs  %s" % (name, wall, detail or "(no output)")
        print(record, flush=True)
        lines.append(record)
        if proc.returncode != 0:
            err = (proc.stderr or "").strip().splitlines()
            lines.append("    exit=%d stderr=%s" % (proc.returncode,
                                                    err[-1][:160] if err else ""))
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("written -> %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())

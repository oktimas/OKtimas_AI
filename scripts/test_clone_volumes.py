#!/usr/bin/env python3
"""Probe every candidate OKTIMAS storage volume with a REAL git clone.

The user wants the 15 GB volumes used, but a volume can be mounted and still be
unusable for git (the `G:` mount answered "could not lock config file … File
exists" and `fsutil` says "no recognized file system").  So this script does not
trust `Get-PSDrive`: it creates a directory, clones a 6 KB repository into it,
reads the commit back, and reports the throughput — then removes the probe.

Run: python scripts/test_clone_volumes.py [--volumes G,T,U,V,W,X,Y,Z]
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import time
from pathlib import Path

PROBE_REPO = "https://github.com/octocat/Hello-World.git"


def free_gb(path: Path) -> float:
    try:
        import ctypes
        free, total, _ = ctypes.c_ulonglong(0), ctypes.c_ulonglong(0), ctypes.c_ulonglong(0)
        if not ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                str(path), ctypes.byref(free), ctypes.byref(total), None):
            return -1.0
        return free.value / 1e9
    except Exception:  # noqa: BLE001
        return -1.0


def probe(letter: str) -> dict:
    root = Path(f"{letter}:\\OKTIMAS_VOLUME_PROBE")
    out = {"volume": f"{letter}:", "exists": Path(f"{letter}:\\").exists()}
    if not out["exists"]:
        out["verdict"] = "missing"
        return out
    out["free_gb"] = round(free_gb(Path(f"{letter}:\\")), 2)
    try:
        root.mkdir(parents=True, exist_ok=True)
        (root / "write.txt").write_text("ok", encoding="ascii")
        out["write"] = (root / "write.txt").read_text(encoding="ascii") == "ok"
        (root / "write.txt").unlink()
    except Exception as exc:  # noqa: BLE001
        out["verdict"] = f"write-fail:{type(exc).__name__}"
        return out
    target = root / "hello"
    t0 = time.time()
    try:
        res = subprocess.run(
            ["git", "clone", "--depth", "1", "--single-branch", PROBE_REPO, str(target)],
            capture_output=True, text=True, timeout=180)
        out["clone_exit"] = res.returncode
        if res.returncode != 0:
            out["verdict"] = "clone-fail"
            out["error"] = (res.stderr or res.stdout).strip().splitlines()[-1][:180]
        else:
            head = subprocess.run(["git", "-C", str(target), "rev-parse", "--short", "HEAD"],
                                  capture_output=True, text=True, timeout=60)
            out["head"] = head.stdout.strip()
            out["verdict"] = "usable" if out["head"] else "clone-norev"
    except Exception as exc:  # noqa: BLE001
        out["verdict"] = f"clone-error:{type(exc).__name__}"
        out["error"] = str(exc)[:160]
    out["seconds"] = round(time.time() - t0, 1)
    try:
        shutil.rmtree(root, ignore_errors=True)
    except Exception:  # noqa: BLE001
        pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--volumes", default="G,T,U,V,W,X,Y,Z")
    args = ap.parse_args()
    letters = [v.strip().upper() for v in args.volumes.split(",") if v.strip()]
    results = []
    for letter in letters:
        r = probe(letter)
        results.append(r)
        print(f"{r['volume']:<3} verdict={r.get('verdict'):<22} free={r.get('free_gb')} GB "
              f"head={r.get('head','')} t={r.get('seconds','')}s "
              f"{r.get('error','')}", flush=True)
    usable = [r["volume"] for r in results if r.get("verdict") == "usable"]
    print("USABLE:", ",".join(usable) if usable else "NONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

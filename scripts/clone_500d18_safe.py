# -*- coding: utf-8 -*-
"""Disk-safe clone runner for the 500-row list (500d18), per 15-row batch.

Why not call clone_multi_dest directly every time: some drive letters are
stale/absent and one of them (Y:) can hang under load, stalling the whole
clone run.  This runner probes each drive in a daemon thread with a timeout and
only passes *responsive* drives to scripts/clone_multi_dest.py.

Usage:
    python scripts/clone_500d18_safe.py --start 1 --end 34
    python scripts/clone_500d18_safe.py --start 1 --end 34 --min-free-gb 2
    python scripts/clone_500d18_safe.py --probe-only
"""
from __future__ import annotations

import argparse
import shutil
import string
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_2026-12-18.txt"
LOGS = ROOT / "logs"
DEST_NAME = "OKTIMAS_REPOS"


def parse_list() -> dict[int, str]:
    rows: dict[int, str] = {}
    for line in LIST_FILE.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = line.split("|")
        if len(p) >= 2 and p[0].strip().isdigit():
            rows[int(p[0].strip())] = p[1].strip()
    return rows


def _probe(dest: str, timeout: float, out: dict) -> None:
    try:
        drive = Path(dest.split(":", 1)[0] + ":\\")
        if not drive.exists():
            out[dest] = ("missing", 0.0)
            return
        free = shutil.disk_usage(str(drive)).free / (1024 ** 3)
        out[dest] = ("ok", free)
    except Exception as exc:  # noqa: BLE001
        out[dest] = ("error:%s" % type(exc).__name__, 0.0)


def probe_dests(timeout: float = 6.0) -> list[str]:
    """Return responsive drives with their free GB, best first."""
    letters = [c for c in string.ascii_uppercase if c not in ("A", "B")]
    dests = ["%s:\\%s" % (c, DEST_NAME) for c in letters]
    out: dict[str, tuple[str, float]] = {}
    threads = [threading.Thread(target=_probe, args=(d, timeout, out), daemon=True)
               for d in dests]
    for t in threads:
        t.start()
    deadline = time.time() + timeout
    for t in threads:
        t.join(max(0.1, deadline - time.time()))
    good = [(d, v[1]) for d, v in out.items() if v[0] == "ok"]
    bad = [(d, v[0]) for d, v in out.items() if v[0] != "ok"]
    good.sort(key=lambda x: -x[1])
    print("responsive: %s" % ", ".join("%s %.1fGB" % (d[:2], f) for d, f in good), flush=True)
    if bad:
        print("unusable:   %s" % ", ".join("%s(%s)" % (d[:2], s) for d, s in bad[:8]), flush=True)
    return [d for d, _ in good]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=34)
    ap.add_argument("--min-free-gb", type=float, default=2.0)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--probe-only", action="store_true")
    args = ap.parse_args(argv)

    rows = parse_list()
    # 1. make sure every batch list file exists
    for b in range(1, 35):
        lo, hi = (b - 1) * 15 + 1, min(b * 15, 500)
        p = ROOT / "brain" / "data" / ("_b%d_500d18.txt" % b)
        if not p.is_file():
            p.write_text("\n".join("%d|%s" % (n, rows[n]) for n in range(lo, hi + 1)
                                   if n in rows) + "\n", encoding="utf-8")

    dests = probe_dests()
    if args.probe_only:
        return 0
    usable = []
    out: dict[str, tuple[str, float]] = {}
    for d in dests:
        _probe(d, 4.0, out)
    for d in dests:
        state = out.get(d, ("missing", 0.0))
        if state[0] == "ok" and state[1] >= args.min_free_gb:
            usable.append(d)
    if not usable:
        print("no usable drive with >= %.1f GB free" % args.min_free_gb)
        return 2
    LOGS.mkdir(exist_ok=True)
    for b in range(args.start, args.end + 1):
        list_txt = ROOT / "brain" / "data" / ("_b%d_500d18.txt" % b)
        if not list_txt.is_file():
            continue
        log = LOGS / ("clone_500d18_b%d.log" % b)
        cmd = [sys.executable, "-X", "utf8", "-B", "-u", "scripts/clone_multi_dest.py",
               "--list", str(list_txt), "--min-free-gb", str(args.min_free_gb),
               "--timeout", str(args.timeout),
               "--manifest", str(ROOT / "brain" / "data" /
                                 ("empire_batch_500d18_b%d_clones.json" % b))]
        for d in usable:
            cmd += ["--dest", d]
        print("[%s] batch %d -> %s" % (time.strftime("%H:%M:%S"), b, ", ".join(d[:2] for d in usable)),
              flush=True)
        with open(log, "a", encoding="utf-8") as fh:
            fh.write("\n===== %s clone batch %d =====\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ"), b))
            fh.flush()
            proc = subprocess.run(cmd, cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT)
        tail = ""
        try:
            lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
            tail = lines[-1] if lines else ""
        except Exception:
            pass
        print("  rc=%s %s" % (proc.returncode, tail[:160]), flush=True)
    print("CLONE_RUN_DONE %d..%d" % (args.start, args.end), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

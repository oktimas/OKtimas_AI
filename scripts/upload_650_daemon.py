"""Keep the 650-list snapshot uploader running until every repo is on a cloud drive.

The DSH session restarts kill background jobs, so a single `upload_snapshots_650.py`
pass often gets only a handful of repos done.  This supervisor runs passes in a
loop until there is nothing left to upload (or `--rounds` passes are done) and
appends every line to `logs/upload_650.out.txt`.

    python scripts/upload_650_daemon.py
    python scripts/upload_650_daemon.py --rounds 3 --timeout 120
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAP = ROOT / "brain" / "data" / "empire_batch_650_snapshots.json"
OUT = ROOT / "logs" / "upload_650.out.txt"


def _counts() -> dict:
    try:
        rows = json.loads(SNAP.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out: dict = {}
    for row in rows:
        st = str(row.get("status", "?"))
        out[st] = out.get(st, 0) + 1
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=0, help="0 = until nothing is left")
    ap.add_argument("--timeout", type=int, default=150)
    ap.add_argument("--sleep", type=int, default=5)
    args = ap.parse_args()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    rounds = 0
    while True:
        rounds += 1
        if args.rounds and rounds > args.rounds:
            print("[daemon] round limit reached", flush=True)
            break
        counts = _counts()
        todo = sum(v for k, v in counts.items()
                   if k not in ("snapshot", "mirrorless"))
        print("[daemon] round %d start — ledger %s" % (rounds, counts), flush=True)
        if todo == 0:
            print("[daemon] nothing left to upload — done", flush=True)
            break
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "upload_snapshots_650.py"),
             "--timeout", str(args.timeout)],
            cwd=str(ROOT), capture_output=True, text=True)
        lines = (proc.stdout or "").splitlines()
        for line in lines[-40:]:
            print("[upload] " + line, flush=True)
        if proc.returncode != 0:
            err = (proc.stderr or "").strip()[-400:]
            print("[daemon] uploader exit %d: %s" % (proc.returncode, err), flush=True)
        after = _counts()
        print("[daemon] round %d end — ledger %s" % (rounds, after), flush=True)
        if after == counts:
            print("[daemon] no progress in this round — sleeping %ds" % (args.sleep * 6),
                  flush=True)
            time.sleep(args.sleep * 6)
        else:
            time.sleep(args.sleep)
    return 0


if __name__ == "__main__":
    sys.exit(main())

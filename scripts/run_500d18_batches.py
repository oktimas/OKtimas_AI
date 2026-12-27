# -*- coding: utf-8 -*-
"""Driver: run the 500d18 pipeline for every 15-row batch in a range, sequentially.

Each batch = 15 rows:
    audit -> curate specs -> seed manifest -> generate modules -> run tests
then clone the batch (resumable, disk-aware) and refresh the generated report.

Resumable: a batch already fully covered (no pending rows) is skipped.
A failed batch stops the loop (log kept in logs/pipeline_500d18_b<k>.log) so a
human/agent can look at the real error instead of hammering a broken state.

Usage:
    python scripts/run_500d18_batches.py --start 5 --end 34
    python scripts/run_500d18_batches.py --start 5 --end 34 --no-clone
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_2026-12-18.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
LOGS = ROOT / "logs"
#: Only drives verified responsive right now (P/W/Z absent, Y hangs under load).
CLONE_DESTS = ["E:\\OKTIMAS_REPOS", "Q:\\OKTIMAS_REPOS", "S:\\OKTIMAS_REPOS",
               "D:\\OKTIMAS_REPOS"]


def parse_list() -> dict[int, str]:
    rows: dict[int, str] = {}
    for line in LIST_FILE.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) >= 2 and parts[0].strip().isdigit():
            rows[int(parts[0].strip())] = parts[1].strip()
    return rows


def batch_pending(batch: int, rows: dict[int, str]) -> bool:
    """True if any row of this batch is neither in the manifest nor audited-missing."""
    lo, hi = (batch - 1) * 15 + 1, min(batch * 15, 500)
    have = set()
    try:
        for r in json.loads(SPECS_FILE.read_text(encoding="utf-8")):
            have.add(str(r.get("slug", "")).lower())
    except Exception:
        have = set()
    audit_file = ROOT / "brain" / "data" / ("_b%d_500d18_audit.json" % batch)
    audited_fail = set()
    try:
        for a in json.loads(audit_file.read_text(encoding="utf-8")):
            if not ((a.get("api") or {}).get("ok")):
                audited_fail.add(str(a.get("slug", "")).lower())
    except Exception:
        pass
    for n in range(lo, hi + 1):
        slug = rows.get(n)
        if not slug:
            continue
        if slug.lower() not in have and slug.lower() not in audited_fail:
            return True
    return False


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=34)
    ap.add_argument("--no-clone", action="store_true")
    ap.add_argument("--retries", type=int, default=1)
    args = ap.parse_args(argv)
    LOGS.mkdir(exist_ok=True)
    rows = parse_list()
    for batch in range(args.start, args.end + 1):
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if not batch_pending(batch, rows):
            print("[%s] batch %d already covered — skipping" % (stamp, batch), flush=True)
            continue
        log = LOGS / ("pipeline_500d18_b%d.log" % batch)
        ok = False
        for attempt in range(args.retries + 1):
            print("[%s] batch %d attempt %d ..." % (stamp, batch, attempt + 1), flush=True)
            with open(log, "a", encoding="utf-8") as fh:
                fh.write("\n===== %s batch %d attempt %d =====\n" % (stamp, batch, attempt + 1))
                fh.flush()
                proc = subprocess.run(
                    [sys.executable, "-X", "utf8", "-B", "-u",
                     "scripts/pipeline_500d18_batch.py", "--batch", str(batch)],
                    cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT)
            if proc.returncode == 0:
                ok = True
                break
            print("  attempt %d failed rc=%s (see %s)" % (attempt + 1, proc.returncode, log), flush=True)
            time.sleep(20)
        if not ok:
            print("STOP: batch %d failed — read the log before continuing" % batch, flush=True)
            return 1
        print("  batch %d OK" % batch, flush=True)
        if not args.no_clone:
            list_txt = ROOT / "brain" / "data" / ("_b%d_500d18.txt" % batch)
            if list_txt.is_file():
                cmd = [sys.executable, "-X", "utf8", "-B", "-u", "scripts/clone_multi_dest.py",
                       "--list", str(list_txt), "--min-free-gb", "3", "--timeout", "600",
                       "--manifest", str(ROOT / "brain" / "data" /
                                          ("empire_batch_500d18_b%d_clones.json" % batch))]
                for d in CLONE_DESTS:
                    cmd += ["--dest", d]
                with open(log, "a", encoding="utf-8") as fh:
                    fh.write("\n===== clone batch %d =====\n" % batch)
                    fh.flush()
                    cproc = subprocess.run(cmd, cwd=str(ROOT), stdout=fh,
                                           stderr=subprocess.STDOUT)
                print("  clone batch %d rc=%s" % (batch, cproc.returncode), flush=True)
        subprocess.run([sys.executable, "-X", "utf8", "-B", "scripts/report_500d18.py"],
                       cwd=str(ROOT))
    print("ALL DONE %d..%d" % (args.start, args.end), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

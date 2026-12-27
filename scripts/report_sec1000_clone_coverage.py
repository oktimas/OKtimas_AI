#!/usr/bin/env python3
"""Union coverage of Hassan's twelfth list (sec1000) clones across E: and T:.

Reads the ledgers only (fast); `--probe-t` additionally tests whether the
TeraBox 1 TB mount currently accepts a write.

Run: python scripts/report_sec1000_clone_coverage.py [--probe-t]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATA = ROOT / "brain" / "data"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe-t", action="store_true")
    args = ap.parse_args()

    from brain import user_batch_sec1000 as ub
    all_nums = {r["num"] for r in ub.repo_rows()}

    main_ledger = json.loads((DATA / "empire_batch_sec1000_clones.json").read_text(encoding="utf-8"))
    e_done = {int(k) for k, v in main_ledger.get("rows", {}).items()
              if v.get("state") in ("snapshot", "cloned")}

    t_path = DATA / "empire_batch_sec1000_t_tarballs.json"
    t_done = set()
    t_failed = set()
    t_bytes = 0
    if t_path.exists():
        t_rows = json.loads(t_path.read_text(encoding="utf-8")).get("rows", {})
        t_done = {int(k) for k, v in t_rows.items() if v.get("state") == "uploaded"}
        t_failed = {int(k) for k, v in t_rows.items() if v.get("state") == "failed"}
        t_bytes = sum(int(v.get("bytes") or 0) for v in t_rows.values()
                      if v.get("state") == "uploaded")

    union = e_done | t_done
    remaining = all_nums - union
    print("list verified repos ........ %d" % len(all_nums))
    print("E: extracted snapshots ..... %d" % len(e_done))
    print("T: 1TB tarballs ............ %d  (%.1f MB)" % (len(t_done), t_bytes / 1024 ** 2))
    print("T: failed (retry later) .... %d" % len(t_failed))
    print("union covered .............. %d / %d" % (len(union), len(all_nums)))
    print("remaining .................. %d" % len(remaining))
    print("only on E: ................. %d" % len(e_done - t_done))
    print("only on T: ................. %d" % len(t_done - e_done))
    print("both ....................... %d" % len(e_done & t_done))

    # where is the 1 TB folder right now?
    try:
        present = sorted(os.listdir(r"T:\OKTIMAS_REPOS_SEC1000")) if os.path.isdir(
            r"T:\OKTIMAS_REPOS_SEC1000") else []
        print("T: folder files ............ %d" % len(present))
    except Exception as exc:  # noqa: BLE001
        print("T: folder unavailable ...... %s" % exc)

    if args.probe_t:
        p = r"T:\OKTIMAS_REPOS_SEC1000\_probe_write.bin"
        ok = False
        try:
            with open(p, "wb") as fh:
                fh.write(b"x" * 65536)
            time.sleep(1.5)
            ok = os.path.exists(p) and os.path.getsize(p) == 65536
            if os.path.exists(p):
                os.remove(p)
        except Exception as exc:  # noqa: BLE001
            print("T: write probe ............ ERR %s: %s" % (type(exc).__name__, str(exc)[:80]))
        else:
            print("T: write probe ............ %s" % ("WRITABLE" if ok else "write failed / vanished"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

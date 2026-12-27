#!/usr/bin/env python3
"""Live status of the 650c clone run.

Reads repo_sync/state/clone_650c.json (written after every 5 repos) and the
on-disk root, so it works even while the cloner is mid-flight.

    python scripts/clone_status_650c.py
    python scripts/clone_status_650c.py --failures
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650c as ub  # noqa: E402

STATE = ROOT / "repo_sync" / "state" / "clone_650c.json"
CLONE_ROOT = Path(r"F:\OKTIMAS_REPOS_W650C")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--failures", action="store_true", help="list failed repos with the reason")
    args = ap.parse_args()

    rows: dict = {}
    for r in ub.repo_rows():
        rows.setdefault(r["slug"].lower(), r)

    state = {"repos": {}}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    repos = state.get("repos") or {}

    counts = Counter(v.get("status") for v in repos.values())
    strategies = Counter(v.get("strategy") for v in repos.values() if v.get("strategy"))

    on_disk = 0
    if CLONE_ROOT.exists():
        try:
            on_disk = sum(1 for p in CLONE_ROOT.iterdir() if p.is_dir())
        except Exception:
            pass

    total = len(rows)
    done = sum(counts.values())
    print(f"requested unique slugs : {total}")
    print(f"attempted this run     : {done}")
    print(f"dirs present on F:     : {on_disk}")
    print(f"outcomes               : {dict(counts) or '(nothing yet)'}")
    print(f"clone strategies       : {dict(strategies) or '(nothing yet)'}")
    if state.get("generated_at"):
        print(f"state written at       : {state['generated_at']}")

    if args.failures:
        bad = [(s, v.get("error", "")[:160]) for s, v in repos.items() if v.get("status") == "failed"]
        print(f"\nfailures ({len(bad)}):")
        for slug, err in bad:
            print(f"  {slug:45s} {err}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

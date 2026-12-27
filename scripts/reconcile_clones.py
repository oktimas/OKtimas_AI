"""Rebuild a clone ledger from what is actually on disk (crash + drive churn safe).

A copy queue can die after cloning (session end, machine reboot, a network drive
vanishing mid-run) and leave a torn/empty `empire_batch_<id>_clones.json`.  The
network volumes also change drive letters between sessions, so this tool scans
**every** drive for the batch's clone folder (plus the legacy fixed locations
used by earlier runs) and reconciles the ledger using the list as the source of
truth:

  dir with a usable .git + HEAD  -> cloned (path, commit, head, verified)
  dir without a usable .git      -> broken (reason)
  listed but absent              -> pending ("not cloned yet")

Nothing is deleted from disk; the ledger is rewritten atomically.

    python scripts/reconcile_clones.py --batch 500d19
    python scripts/reconcile_clones.py --batch 500d19 --dry-run
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

BATCH_MODULES = {
    "948": "brain.user_batch_948",
    "650b": "brain.user_batch_650b",
    "168": "brain.user_batch_168",
    "500d19": "brain.user_batch_500d19",
}
BATCH_TAGS = {"948": "948", "650b": "650B", "168": "168", "500d19": "500D19"}
LEGACY_TARGETS = {
    "948": [Path("C:/OKTIMAS_REPOS_948"), Path("D:/OKTIMAS_REPOS_948")],
    "650b": [Path("D:/OKTIMAS_REPOS_650B")],
    "168": [Path("D:/OKTIMAS_REPOS_168")],
    "500d19": [],
}


def discover_targets(batch: str) -> list:
    tag = BATCH_TAGS.get(batch, batch.upper())
    out = []
    for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        p = Path(letter + ":/OKTIMAS_REPOS_" + tag)
        try:
            if p.is_dir():
                out.append(p)
        except Exception:
            continue
    for p in LEGACY_TARGETS.get(batch, []):
        try:
            if p.is_dir() and p not in out:
                out.append(p)
        except Exception:
            continue
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", required=True, choices=sorted(BATCH_MODULES))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    mod = importlib.import_module(BATCH_MODULES[args.batch])
    bases = discover_targets(args.batch)
    if not bases:
        print("no target directory found for batch %s (drives may be unmounted)" % args.batch)
        return 2

    # slug_lower -> (base, dirname) — first found wins
    on_disk = {}
    for base in bases:
        try:
            for entry in os.scandir(base):
                if entry.is_dir():
                    on_disk.setdefault(entry.name.replace("__", "/").lower(), (base, entry.name))
        except Exception as exc:
            print("scan failed for %s: %s" % (base, exc))

    out = []
    for row in mod.repo_rows():
        key = row["slug_lower"]
        hit = on_disk.get(key)
        if not hit:
            out.append({"slug": row["slug"], "num": row["num"], "status": "pending",
                        "reason": "not cloned yet"})
            continue
        base, name = hit
        path = str(base / name)
        head = ""
        if (Path(path) / ".git").is_dir():
            try:
                head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"],
                                      capture_output=True, text=True,
                                      stdin=subprocess.DEVNULL).stdout.strip()
            except Exception:
                head = ""
        if head:
            out.append({"slug": row["slug"], "num": row["num"], "status": "cloned",
                        "path": path, "commit": head, "head": head, "verified": True,
                        "note": "ledger rebuilt from disk"})
        else:
            out.append({"slug": row["slug"], "num": row["num"], "status": "broken",
                        "path": path, "reason": "directory present but no usable .git"})

    counts = {}
    for item in out:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    print("batch %s · %d rows · %s · targets %s" % (
        args.batch, len(out), json.dumps(counts), ", ".join(str(b) for b in bases)))
    if args.dry_run:
        return 0
    ledger = ROOT / "brain" / "data" / ("empire_batch_%s_clones.json" % args.batch)
    tmp = ledger.with_suffix(".tmp")
    tmp.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, ledger)
    print("wrote %s" % ledger.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())

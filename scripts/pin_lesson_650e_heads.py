#!/usr/bin/env python3
"""Pin the exact HEAD commit of every verified 650e repo (no disk cost).

Disk on this machine cannot hold the batch (D: ~0.6 GB free, the full clone set
is ~68 GB), so cloning is budgeted separately by `scripts/clone_batch_650e.py`.
This script records, for every unique slug, the commit that `HEAD` points at
right now — reproducible evidence that the repo exists and a pin the clone can
be verified against later.

    python scripts/pin_lesson_650e_heads.py [--workers 6]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650e as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_batch_650e_heads.json"


def head(slug: str) -> dict:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = "echo"
    try:
        proc = subprocess.run(
            ["git", "-c", "credential.helper=", "ls-remote", "--symref",
             "https://github.com/%s.git" % slug, "HEAD"],
            capture_output=True, text=True, timeout=60, env=env,
        )
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc)[:160]}
    if proc.returncode != 0:
        return {"status": "error", "error": (proc.stderr or "")[-200:]}
    sha = branch = ""
    for line in proc.stdout.splitlines():
        if line.startswith("ref:"):
            branch = line.split("ref:", 1)[1].split("HEAD")[0].strip()
        elif line.strip().endswith("HEAD"):
            sha = line.split("\t")[0].strip()
    return {"status": "ok" if sha else "error", "head": sha, "branch": branch}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    slugs = sorted({r["slug"] for r in ub.repo_rows()})
    print("pinning %d unique slugs" % len(slugs))
    out: dict = {}
    done = {"n": 0}

    def work(slug):
        res = head(slug)
        out[slug] = res
        done["n"] += 1
        if done["n"] % 25 == 0:
            print("  %d/%d" % (done["n"], len(slugs)), flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(work, slugs))

    ok = sum(1 for v in out.values() if v["status"] == "ok")
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list": "650e",
        "pinned": ok,
        "failed": len(out) - ok,
        "heads": out,
    }
    OUT.write_text(json.dumps(payload, indent=1, sort_keys=True), encoding="utf-8")
    print("pinned %d/%d -> %s" % (ok, len(out), OUT.name))
    return 0


if __name__ == "__main__":
    sys.exit(main())

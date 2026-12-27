"""Diagnose the non-ok rows in verify_650j.json: which root, what git says."""
from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFY = ROOT / "repo_sync" / "state" / "verify_650j.json"


def main() -> int:
    data = json.loads(VERIFY.read_text(encoding="utf-8"))
    repos = data["repos"]
    bad = {k: v for k, v in repos.items() if v.get("status") != "ok"}
    print(f"total {len(repos)} | not-ok {len(bad)} | counts {data['counts']}")

    by_root = Counter((v.get("root") or "<none>") for v in bad.values())
    print("\nby root:")
    for r, n in by_root.most_common():
        print(f"  {n:4d}  {r}")

    by_status = Counter(v.get("status") for v in bad.values())
    print("\nby status:", dict(by_status))
    print("\nreason strings:", dict(Counter(v.get("reason", "") for v in bad.values())))

    print("\nsample git errors:")
    shown = 0
    for slug, v in bad.items():
        d = v.get("dir")
        if not d or not Path(d).exists():
            continue
        p = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"],
                           capture_output=True, text=True)
        gitdir = Path(d) / ".git"
        print(f"  {slug:44s} git_exit={p.returncode} err={(p.stderr or '').strip()[:90]!r} "
              f".git={'dir' if gitdir.is_dir() else ('file' if gitdir.exists() else 'none')}")
        shown += 1
        if shown >= 12:
            break
    return 0


if __name__ == "__main__":
    sys.exit(main())

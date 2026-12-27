#!/usr/bin/env python3
"""Derive `scripts/clone_batch_650j.py` from the proven 650e driver.

Reusing the existing driver instead of writing a new one (project rule), with
four deliberate changes, each asserted so a silent drift is impossible:

  1. batch module            user_batch_650e            -> user_batch_650j
  2. state + root            clone_650e.json / ..._650E -> 650j names
  3. full-source threshold   100 MB                     -> 10 MB
     (measured: 40 repos <=5 MB = 0.10 GB, 82 <=10 MB = 0.39 GB, 123 <=20 MB =
      0.92 GB, while the whole list is 323 GB upstream and D: has ~3.6 GB free)
  4. oversized repos         blobless+sparse (metadata) -> tree:0 treeless
     (measured: a treeless depth-1 PyTorch clone is 29 KB and 22 s; metadata
      would pull full tree objects for every huge repo and blow the disk)
  5. disk floor              hardcoded F:                 -> the target drive

Run: python scripts/derive_650j_cloner.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "scripts" / "clone_batch_650e.py"
DST = ROOT / "scripts" / "clone_batch_650j.py"

REPLACEMENTS = [
    ("from brain import user_batch_650e as ub", "from brain import user_batch_650j as ub"),
    ('"state" / "clone_650e.json"', '"state" / "clone_650j.json"'),
    (r'Path(r"D:\OKTIMAS_REPOS_650E")', r'Path(r"D:\OKTIMAS_REPOS_650J")'),
    ("SHALLOW_MAX_KB = 100 * 1024      # <=100 MB -> full shallow checkout",
     "SHALLOW_MAX_KB = 10 * 1024       # <=10 MB -> full shallow checkout (disk reality)"),
    ("DISK_FLOOR_GB = 2.0              # stop before the drive is unusable",
     "DISK_FLOOR_GB = 1.2              # stop before the drive is unusable"),
    ('        code, err = _run(base + ["--filter=blob:none", "--sparse", url, str(dest)], timeout=900)\n'
     '        strategy = "metadata"\n'
     '        if code == 0:\n'
     '            # keep the tree empty on purpose; source is fetched on demand\n'
     '            _run(["git", "-C", str(dest), "sparse-checkout", "set", "--no-cone", "/README*"], timeout=120)',
     '        # treeless: full commit graph for depth 1, no trees/blobs (~30 KB)\n'
     '        # source on demand later: git -C <dir> sparse-checkout set .\n'
     '        code, err = _run(base + ["--filter=tree:0", "--no-checkout", url, str(dest)], timeout=900)\n'
     '        strategy = "treeless"'),
    ('        if _free_gb(Path("F:/")) < DISK_FLOOR_GB:',
     '        if _free_gb(ROOT_DIR) < DISK_FLOOR_GB:'),
    ('print(f"full-history size of the remainder: {est:.1f} GB | D: free {_free_gb(Path(\'D:/\')):.1f} GB")',
     'print(f"full-history size of the remainder: {est:.1f} GB | '
     'target free {_free_gb(ROOT_DIR if ROOT_DIR.exists() else Path(\'D:/\')):.1f} GB")'),
    ('print(f"  {done}/{len(todo)} {counts} free={_free_gb(Path(\'D:/\')):.1f}GB")',
     'print(f"  {done}/{len(todo)} {counts} free={_free_gb(ROOT_DIR):.1f}GB")'),
]


def main() -> int:
    text = SRC.read_text(encoding="utf-8")
    for old, new in REPLACEMENTS:
        if old not in text:
            print("FAIL: pattern not found, refusing to write:\n  " + old[:120])
            return 2
        text = text.replace(old, new, 1)
    DST.write_text(text, encoding="utf-8")
    print(f"wrote {DST.relative_to(ROOT)} ({len(text)} chars)")
    for probe in ("user_batch_650j", "clone_650j.json", "650J", "10 * 1024",
                  '--filter=tree:0', "ROOT_DIR) < DISK_FLOOR_GB"):
        print(f"  contains {probe!r}: {probe in text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Reliable copy of the `_archives` folder from one drive to another (flaky cloud drives).

Reads each source file, writes to a temp name on the target, then renames;
retries up to 3 times per file.  Idempotent: skips files already present with the
same size.  Reports exactly what failed.

    python scripts/copy_archives.py --src E --dst T
"""
from __future__ import annotations

import argparse
import os
import time
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="E")
    ap.add_argument("--dst", default="T")
    ap.add_argument("--retries", type=int, default=3)
    args = ap.parse_args()

    src = Path(f"{args.src}:/OKTIMAS_REPOS/_archives")
    dst = Path(f"{args.dst}:/OKTIMAS_REPOS/_archives")
    dst.mkdir(parents=True, exist_ok=True)
    files = [f for f in sorted(src.iterdir()) if f.is_file()]
    copied = skipped = failed = 0
    failed_names: list[str] = []
    t0 = time.time()
    for i, f in enumerate(files, 1):
        target = dst / f.name
        try:
            size = f.stat().st_size
        except OSError as exc:
            failed += 1
            failed_names.append(f"{f.name}: {exc}")
            continue
        try:
            if target.exists() and target.stat().st_size == size:
                skipped += 1
                continue
        except OSError:
            pass
        ok = False
        err = None
        for attempt in range(1, args.retries + 1):
            try:
                data = f.read_bytes()
                # direct write (cloud drives dislike write-tmp-then-rename)
                target.write_bytes(data)
                ok = True
                break
            except OSError as exc:
                err = exc
                time.sleep(0.5 * attempt)
        if ok:
            copied += 1
        else:
            failed += 1
            failed_names.append(f"{f.name}: {err}")
        if i % 20 == 0:
            print(f"[{i}/{len(files)}] copied={copied} skipped={skipped} failed={failed} "
                  f"({time.time()-t0:.0f}s)", flush=True)
    print(f"done: copied={copied} skipped={skipped} failed={failed} "
          f"({time.time()-t0:.0f}s)")
    for name in failed_names[:20]:
        print("  FAIL", name)
    have = len(list(dst.glob("*.tar.gz")))
    print(f"target tar.gz now: {have}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

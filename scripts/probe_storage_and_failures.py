"""Two facts in one run, both needed before any storage decision:

1. Real throughput of the 15 GB rclone mounts (a 1 MB write is latency, not
   bandwidth — 8 MB gives a usable MB/s number).
2. Which paths the 231 FileNotFoundError failures are actually missing.

Nothing is deleted except this script's own temp files.

Run: python scripts/probe_storage_and_failures.py
"""
from __future__ import annotations

import json
import re
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAILURES = ROOT / "_suite_failures.json"
BLOCK = b"\0" * (8 * 1024 * 1024)  # 8 MB


def throughput(drive: str) -> str:
    base = Path(drive + ":\\OKTIMAS_TEST")
    try:
        base.mkdir(parents=True, exist_ok=True)
        f = base / "probe.bin"
        t0 = time.time()
        f.write_bytes(BLOCK)
        dt = time.time() - t0
        f.unlink(missing_ok=True)
        mb = len(BLOCK) / (1024 * 1024)
        return f"{drive}: 8 MB in {dt:.1f}s = {mb / dt:.2f} MB/s"
    except Exception as exc:  # noqa: BLE001
        return f"{drive}: FAIL {exc}"


def local_throughput() -> str:
    f = Path("D:/_oktimas_probe.bin")
    try:
        t0 = time.time()
        f.write_bytes(BLOCK)
        dt = time.time() - t0
        f.unlink(missing_ok=True)
        mb = len(BLOCK) / (1024 * 1024)
        return f"D: 8 MB in {dt:.2f}s = {mb / dt:.2f} MB/s"
    except Exception as exc:  # noqa: BLE001
        return f"D: FAIL {exc}"


def failures() -> tuple[int, Counter, list]:
    data = json.loads(FAILURES.read_text(encoding="utf-8"))
    kinds = Counter()
    missing_paths = []
    for item in data:
        kind = item.get("kind") or ""
        kinds[kind.split(":", 1)[0][:40]] += 1
        m = re.search(r"cannot find the (?:path|file) specified: '([^']+)'", kind)
        if m:
            missing_paths.append(m.group(1))
    return len(data), kinds, missing_paths


def main() -> int:
    print("== storage (8 MB write) ==")
    for d in ("X", "S"):
        print("  " + throughput(d))
    print("  " + local_throughput())

    total, kinds, paths = failures()
    print(f"\n== suite failures on disk: {total} ==")
    for k, v in kinds.most_common(8):
        print(f"  {v:4d}  {k}")
    print(f"\nmissing paths captured: {len(paths)}")
    roots = Counter()
    for p in paths:
        parts = re.split(r"[\\/]", p)
        roots["/".join(parts[:3])] += 1
    print("top missing-path prefixes:")
    for r, n in roots.most_common(12):
        print(f"  {n:4d}  {r}")
    for p in paths[:10]:
        print("   e.g.", p[:140])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

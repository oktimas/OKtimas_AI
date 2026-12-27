#!/usr/bin/env python3
"""Honest status report for Hassan's twelfth list (sec1000), from the evidence
files already on disk.  Read-only.

Run: python scripts/report_lesson_sec1000_status.py [--full]
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
BATCH = "sec1000"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()

    check = json.loads((DATA / f"empire_batch_{BATCH}_url_check.json").read_text(encoding="utf-8"))
    rows = check["rows"]
    ok = {k: v for k, v in rows.items() if v.get("status") == "ok"}
    bad = {k: v for k, v in rows.items() if v.get("status") != "ok"}

    print("rows %d · ok %d · not-found %d" % (len(rows), len(ok), len(bad)))
    print("not-found rows:")
    for num in sorted(bad, key=int):
        print("  %4s %s" % (num, bad[num]["slug"]))

    lic = collections.Counter(v.get("license", "?") for v in ok.values())
    print("licenses:", ", ".join("%s %d" % (k, n) for k, n in lic.most_common()))
    sizes = sorted((v.get("size_kb", 0) for v in ok.values()))
    if sizes:
        total = sum(sizes) / 1024 / 1024
        p = lambda q: sizes[int(q * (len(sizes) - 1))] / 1024  # noqa: E731
        print("size_kb total %.1f GB · p50 %.0f MB · p90 %.0f MB · max %.1f GB" % (
            total, p(0.5), p(0.9), sizes[-1] / 1024 / 1024))
    langs = collections.Counter(v.get("language") or "?" for v in ok.values())
    print("languages:", ", ".join("%s %d" % (k, n) for k, n in langs.most_common(10)))
    archived = [v["slug"] for v in ok.values() if v.get("archived")]
    print("archived upstream: %d %s" % (len(archived), archived[:10]))

    if args.full:
        for num in sorted(ok, key=int):
            v = ok[num]
            print("%4s %-55s %-12s %8d%s" % (
                num, v.get("full_name", ""), v.get("license", ""), v.get("size_kb", 0),
                " ARCHIVED" if v.get("archived") else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())

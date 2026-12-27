#!/usr/bin/env python3
"""Print the live domain vocabulary so a new batch reuses it instead of
inventing duplicates.  Read-only.

Run: python scripts/dump_empire_domains.py [--filter sec]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--filter", default="")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    from brain import empire_repos as er

    domains = sorted(er.DOMAIN_OPS.items())
    needle = args.filter.lower()
    lines = ["domains: %d · ops: %d" % (len(er.DOMAIN_OPS), len(er.OP_IMPL))]
    for domain, ops in domains:
        if needle and needle not in domain:
            continue
        lines.append("%-28s %s" % (domain, " ".join(ops)))
    text = "\n".join(lines)
    print(text)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

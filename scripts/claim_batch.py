#!/usr/bin/env python3
"""Claim / release a user-list id before a batch (Stage 0 convention).

Two live sessions must never process the same list id (650g/650h/650i were all
taken mid-run on 2026-12-16).  This CLI wraps `brain.platform_locks`:

    python scripts/claim_batch.py status
    python scripts/claim_batch.py check 650x
    python scripts/claim_batch.py claim 650x --owner hassan --ttl 12
    python scripts/claim_batch.py release 650x --owner hassan

Exit codes: 0 ok, 1 conflict/invalid, 2 usage error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import platform_locks  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="claim a list id for one session")
    ap.add_argument("action", choices=["status", "check", "claim", "release"])
    ap.add_argument("list_id", nargs="?", default="")
    ap.add_argument("--owner", default="session", help="session identifier")
    ap.add_argument("--ttl", type=float, default=platform_locks.DEFAULT_TTL_HOURS,
                    help="claim lifetime in hours (default 12)")
    ap.add_argument("--note", default="")
    ap.add_argument("--all", action="store_true", help="status: include expired")
    args = ap.parse_args(argv)

    if args.action == "status":
        out = platform_locks.claims(include_expired=args.all)
    elif args.action == "check":
        out = platform_locks.tool_platform_claim(action="check",
                                                 list_id=args.list_id)
    elif args.action == "claim":
        out = platform_locks.claim(args.list_id, args.owner, args.ttl, args.note)
    else:
        out = platform_locks.release(args.list_id, args.owner)

    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())

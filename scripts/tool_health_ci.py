"""CI gate for the tool census: exit 1 if any registered tool is broken.

Offline and deterministic. The registry import is lazy by design, so this is
intentionally a standalone gate rather than part of the fast precommit check.

Usage:
    python scripts/tool_health_ci.py [--json path]
"""
from __future__ import annotations

import json
import os
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
if BASE not in sys.path:
    sys.path.insert(0, BASE)


def main(argv: list[str] | None = None) -> int:
    args = list(argv if argv is not None else sys.argv[1:])
    from roadmap.tool_health import collect_status, fix_loop

    started = time.perf_counter()
    status = collect_status()
    status["fix_plan"] = fix_loop(status)
    status["seconds"] = round(time.perf_counter() - started, 3)

    if "--json" in args:
        index = args.index("--json")
        if index + 1 < len(args):
            with open(args[index + 1], "w", encoding="utf-8") as fh:
                json.dump(status, fh, indent=2, ensure_ascii=False)
                fh.write("\n")

    print(f"TOOL_CENSUS total={status['total']} healthy={status['healthy']} "
          f"broken={len(status['broken'])} seconds={status['seconds']}")
    for row in status["broken"][:10]:
        print(f"  BROKEN {row['name']}: {row['reason']} -> {row['fix_hint']}")
    return 0 if status.get("ok") and not status["broken"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

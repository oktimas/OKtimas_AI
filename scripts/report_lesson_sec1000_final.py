#!/usr/bin/env python3
"""One-shot, read-only scorecard for batch sec1000 (used in the final report).

Run: python scripts/report_lesson_sec1000_final.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    from brain import user_batch_sec1000 as ub
    from brain import lesson_sec1000_specs as specs
    from brain import empire_domains_lesson_sec1000 as dom
    from brain import empire_repos as er
    from brain import tool_registry as reg

    manifest = json.loads((ROOT / "brain" / "data" / "empire_specs.json").read_text(encoding="utf-8"))
    mine = [r for r in manifest if str(r.get("list_id", "")) == "sec1000"]
    clones = json.loads((ROOT / "brain" / "data" / "empire_batch_sec1000_clones.json")
                        .read_text(encoding="utf-8"))["rows"]
    status = ub.status()

    print("list rows ................. %d" % status["rows"])
    print("direct / alias / none ..... %d / %d / %d" % (
        status["resolved_direct"], status["resolved_alias"], status["no_upstream"]))
    print("verified repo rows ........ %d" % status["repo_rows"])
    print("curated specs ............. %d" % len(specs.SPECS))
    print("domains used .............. %d" % len({d for d, _ in specs.SPECS.values()}))
    print("new domains (this batch) .. %d · new ops %d" % (
        len(dom.DOMAINS), sum(len(v) for v in dom.DOMAINS.values())))
    print("manifest rows owned ....... %d" % len(mine))
    print("programme rows (total) .... %d" % len(manifest))
    print("domain ops (total) ........ %d" % len(er.OP_IMPL))
    print("tool registry entries ..... %d" % len(reg.TOOLS))
    print("empire tools .............. %d" % len(er.tools()))
    cloned = sum(1 for r in clones.values() if r.get("state") == "cloned")
    deferred = sum(1 for r in clones.values() if r.get("state") == "deferred")
    print("cloned / deferred ......... %d / %d" % (cloned, deferred))
    return 0


if __name__ == "__main__":
    sys.exit(main())

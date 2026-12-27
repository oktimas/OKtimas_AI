# -*- coding: utf-8 -*-
"""CAD-690 truth audit — kaunsi repo ASAL me OKTIMAS ke andar hai.

Outputs
  docs/repo_queue_parts/cad690_audit_<YYYY-MM-DD>.json   (machine)
  docs/repo_queue_parts/cad690_audit_<YYYY-MM-DD>.md     (human report)
  brain/data/cad690_state.json                           (adapter engine cache)

Usage
  python scripts/cad690_audit.py                 # cached scan (fast)
  python scripts/cad690_audit.py --rescan        # full rescan
  python scripts/cad690_audit.py --missing       # sirf missing list print
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from scripts import cad690_engine as eng  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rescan", action="store_true", help="har clone dobara scan karo")
    ap.add_argument("--missing", action="store_true", help="sirf missing rows print karo")
    args = ap.parse_args(argv)

    snap = eng.snapshot(regen_scan=args.rescan)
    eng.save_snapshot(snap)

    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    os.makedirs(eng.AUDIT_DIR, exist_ok=True)
    jpath = os.path.join(eng.AUDIT_DIR, "cad690_audit_%s.json" % day)
    with open(jpath, "w", encoding="utf-8") as fh:
        json.dump(snap, fh, ensure_ascii=False, indent=0, sort_keys=True)

    repos = snap["repos"]
    cloned = [k for k, v in repos.items() if v["status"] == "CLONED"]
    nogit = [k for k, v in repos.items() if v["status"] == "SOURCE_NO_GIT"]
    missing = [k for k, v in repos.items() if v["status"] == "MISSING"]

    if args.missing:
        for key in missing:
            print(repos[key]["slug"], repos[key]["url"], sep=" -> ")
        return 0

    by_lic = {}
    for key in cloned:
        spdx = (repos[key].get("scan") or {}).get("license", {}).get("spdx", "unknown")
        by_lic[spdx] = by_lic.get(spdx, 0) + 1

    lines = [
        "# CAD-690 — Truth Audit (%s UTC)" % day,
        "",
        "| metric | value |",
        "|---|---|",
        "| total rows | %d |" % snap["total"],
        "| CLONED (git + files) | %d |" % len(cloned),
        "| SOURCE_NO_GIT (files, no .git) | %d |" % len(nogit),
        "| MISSING | %d |" % len(missing),
        "| present on disk (cloned+nogit) | %d |" % (len(cloned) + len(nogit)),
        "",
        "## Licenses (cloned only)",
        "",
    ]
    for spdx, count in sorted(by_lic.items(), key=lambda kv: -kv[1]):
        lines.append("- `%s`: %d" % (spdx, count))
    lines += ["", "## Missing rows (%d)" % len(missing), ""]
    lines += ["- %d. `%s` — %s" % (repos[k]["n"], repos[k]["slug"], repos[k]["url"])
              for k in missing]
    mpath = os.path.join(eng.AUDIT_DIR, "cad690_audit_%s.md" % day)
    with open(mpath, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")

    print("total=%d cloned=%d no_git=%d missing=%d"
          % (snap["total"], len(cloned), len(nogit), len(missing)))
    print("json:", jpath)
    print("md  :", mpath)
    return 0


if __name__ == "__main__":
    sys.exit(main())

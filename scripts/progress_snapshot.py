# -*- coding: utf-8 -*-
"""One-command progress snapshot: 600-list + empire pipeline numbers.

Kya dikhata hai
    * 600-list audit: kitne rows, kitne licence-verified (with evidence), dead
    * repo cards: total, real clone on disk, metadata-only
    * queue (4719 rows): status split
    * deep adapters: kitne repos ke native adapters hain (repo14_NNN)
    * disk free (clone roots)
    * mission meters: % verification, % clone, % deep adapters

Usage: python scripts/progress_snapshot.py [--json]
"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from batch14_license_check import rows as list_rows  # noqa: E402

AUDIT = os.path.join(ROOT, "brain", "data", "batch14_license_check.jsonl")
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
REBUILD = os.path.join(ROOT, "brain", "data", "repo_cards.rebuild.json")
QUEUE = os.path.join(ROOT, "docs", "oktimas_repo_queue.json")
BRAIN = os.path.join(ROOT, "brain")
MODULE_RX = re.compile(r"^repo14_(\d{3})_[a-z0-9_]+\.py$")

VERIFIED = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "MPL-2.0",
            "GPL-2.0", "GPL-3.0", "LGPL-2.1", "LGPL-3.0", "AGPL-3.0", "ISC",
            "Unlicense", "CC0-1.0", "CC-BY-4.0", "EPL-2.0", "Artistic-2.0"}


def jload(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return default


def main():
    out = {}
    audit = {}
    if os.path.exists(AUDIT):
        for line in open(AUDIT, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            audit[rec.get("num")] = rec
    # dead links
    dead = set()
    links_path = os.path.join(ROOT, "docs", "repo14_links_2026-12-10.json")
    for rec in jload(links_path, []):
        if rec.get("status") == 404:
            dead.add(rec.get("num"))
    verified = sum(1 for rec in audit.values()
                   if rec.get("spdx") in VERIFIED and rec.get("evidence"))
    rows = list(list_rows())
    total = len(rows) or 600
    out["list_rows"] = len(rows)
    out["licence_verified"] = verified
    out["licence_verified_pct"] = round(100.0 * verified / total, 1)
    out["audit_rows"] = len(audit)
    out["dead_upstreams"] = len(dead)

    cards = jload(CARDS, {})
    rebuilt = jload(REBUILD, {})
    best = rebuilt if len(rebuilt) > len(cards) else cards
    out["cards_total"] = len(best)
    out["cards_current_file"] = len(cards)
    out["cards_rebuild_snapshot"] = len(rebuilt)
    out["clones_on_disk"] = sum(1 for v in best.values() if v.get("present"))

    queue = jload(QUEUE, [])
    status = {}
    for rec in queue:
        status[rec.get("status")] = status.get(rec.get("status"), 0) + 1
    out["queue_rows"] = len(queue)
    out["queue_cloned"] = status.get("CLONED_VERIFIED_CARD", 0)
    out["queue_pending"] = status.get("PENDING", 0)
    out["queue_status"] = status

    deep = {int(m.group(1)) for name in os.listdir(BRAIN)
            for m in [MODULE_RX.match(name)] if m}
    out["deep_adapters"] = len(deep)
    out["deep_adapter_rows"] = sorted(deep)[:60]

    disks = {}
    for root in (r"D:\OKTIMAS_REPOS", r"F:\OKTIMAS_REPOS"):
        drive = os.path.splitdrive(root)[0] + "\\"
        if os.path.isdir(drive):
            disks[drive] = round(shutil.disk_usage(drive).free / (1024 ** 3), 2)
    out["free_gb"] = disks

    if "--json" in sys.argv:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0

    print("600-list rows            : %d" % out["list_rows"])
    print("licence verified+evidence: %d  (%.1f%%)" % (out["licence_verified"],
                                                     out["licence_verified_pct"]))
    print("dead upstreams (404)     : %d" % out["dead_upstreams"])
    print("cards (best snapshot)    : %d  [current file %d / rebuild %d]"
          % (out["cards_total"], out["cards_current_file"],
             out["cards_rebuild_snapshot"]))
    print("clones on disk           : %d" % out["clones_on_disk"])
    print("queue (4719)             : cloned %d · pending %d"
          % (out["queue_cloned"], out["queue_pending"]))
    print("deep native adapters     : %d" % out["deep_adapters"])
    print("free disk (GB)           : %s" % out["free_gb"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

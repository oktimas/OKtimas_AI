# -*- coding: utf-8 -*-
"""Finalise licence facts + dead-upstream handling for the new b14 clients.

Proof used (2026-12-09):
  * redmine/redmine  -> LICENSE.txt "GNU General Public License" (GPL-2.0)
  * Mailu/Mailu      -> LICENSE.md "MIT License"
  * wazuh/wazuh      -> LICENSE "GNU General Public License (version 2)"
  * OpenCTI-Platform/opencti -> LICENSE "Apache License, Version 2.0"
  * crafty-controller/crafty-4 -> HTTP 404, repo gone: client removed,
    queue row marked UPSTREAM_NOT_FOUND.

Usage: python -B scripts/fix_b14_client_licenses.py
"""
from __future__ import annotations

import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAIN = os.path.join(BASE, "brain")
QUEUE = os.path.join(BASE, "docs", "oktimas_repo_queue.json")

FIX = [
    (os.path.join(BRAIN, "repo14_059_redmine.py"), "redmine/redmine", "GPL-2.0"),
    (os.path.join(BRAIN, "repo14_160_mailu.py"), "Mailu/Mailu", "MIT"),
    (os.path.join(BRAIN, "repo14_467_wazuh.py"), "wazuh/wazuh", "GPL-2.0"),
    (os.path.join(BRAIN, "repo14_473_opencti.py"), "OpenCTI-Platform/opencti", "Apache-2.0"),
]
DEAD = [(os.path.join(BRAIN, "repo14_521_crafty.py"), "crafty-controller/crafty-4")]


def main():
    queue = json.load(open(QUEUE, encoding="utf-8"))
    by_repo = {(e.get("repo") or "").lower(): e for e in queue}
    for path, repo, lic in FIX:
        if not os.path.exists(path):
            print("missing module", path)
            continue
        text = open(path, encoding="utf-8").read()
        text = text.replace("License: **unverified**", "License: **%s**" % lic)
        text = text.replace('LICENSE = "unverified"', 'LICENSE = "%s"' % lic)
        text = text.replace("license': 'unverified'", "license': %r" % lic)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        e = by_repo.get(repo.lower())
        if e is not None:
            e["license"] = lic
        print("licence set %-34s %s" % (repo, lic))

    for path, repo in DEAD:
        if os.path.exists(path):
            os.remove(path)
            print("removed dead-upstream client", os.path.basename(path))
        e = by_repo.get(repo.lower())
        if e is not None:
            e["status"] = "UPSTREAM_NOT_FOUND"
            e["note"] = ("upstream checked 2026-12-09: github.com/%s returns HTTP 404 "
                         "(repo removed/renamed); no client kept" % repo)
            ev = e.setdefault("evidence", {})
            ev.pop("adapter_module", None)
            ev["upstream_checked_ts"] = "2026-12-09"
            print("queue row %s -> UPSTREAM_NOT_FOUND" % e.get("queue_id"))

    tmp = QUEUE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(queue, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp, QUEUE)
    print("queue written")
    return 0


if __name__ == "__main__":
    sys.exit(main())

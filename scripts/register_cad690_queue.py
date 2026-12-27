# -*- coding: utf-8 -*-
"""Register Hassan's CAD/CNC 690-list totally-new repos in the master queue.

Follows batch_911 registration conventions:
  - only TOTALLY NEW rows from batch_cad690_summary are appended
  - status REGISTERED, all verification flags false (no fake DONE)
  - sources entry points at docs/repo_queue_parts/batch_cad690_list_2026-12-07
  - queue_id continues from current max; sequential order preserved
  - backup: docs/oktimas_repo_queue.backup_before_cad690_2026-12-07.json
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUMMARY = os.path.join(HERE, "docs", "repo_queue_parts", "batch_cad690_summary_2026-12-07.txt")
QUEUE = os.path.join(HERE, "docs", "oktimas_repo_queue.json")
SOURCE_TAG = "docs/repo_queue_parts/batch_cad690_list_2026-12-07"


def main():
    txt = open(SUMMARY, encoding="utf-8").read()
    sec = txt.split("== TOTALLY NEW (")[1].split("==", 1)[1]
    rows = []
    for line in sec.splitlines():
        m = re.match(r"(\d+)\. (.+?) -> (https://github\.com/[\w\-\.]+/[\w\-\.]+)", line.strip())
        if m:
            rows.append((int(m.group(1)), m.group(2).strip(), m.group(3)))
    rows.sort(key=lambda r: r[0])
    print("new rows to register:", len(rows))

    queue = json.load(open(QUEUE, encoding="utf-8"))
    before = len(queue)
    existing_keys = {(e.get("key") or "").lower() for e in queue}
    maxid = max(e["queue_id"] for e in queue)

    added = 0
    for (num, label, url) in rows:
        path = url.split("github.com/", 1)[1].rstrip("/")
        key = path.lower()
        if key in existing_keys:
            continue
        maxid += 1
        queue.append({
            "queue_id": maxid,
            "name": path,
            "repo": path,
            "url": url,
            "key": path,
            "sources": [{
                "source": SOURCE_TAG,
                "order": num,
                "original_number": str(num),
                "note": "CAD/CNC 690-list; D: full (0GB free) — clone pending, "
                        "pip-adapter integration pattern",
            }],
            "status": "REGISTERED",
            "license_verified_this_pass": False,
            "upstream_code_vendored": False,
            "native_registered_verified": False,
            "tests_verified_this_pass": False,
            "docs_verified_this_pass": False,
            "sequential": True,
        })
        existing_keys.add(key)
        added += 1

    # validate before write
    assert all(isinstance(e.get("queue_id"), int) for e in queue)
    ids = [e["queue_id"] for e in queue]
    assert len(ids) == len(set(ids)), "duplicate queue_id"
    json.dump(queue, open(QUEUE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("before=%d added=%d after=%d" % (before, added, len(queue)))


if __name__ == "__main__":
    main()

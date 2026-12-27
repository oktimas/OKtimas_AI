# -*- coding: utf-8 -*-
"""Batch 14 (600 repos) — merge parts, duplicate check, master-queue registration.

Follows the batch_911 / cad690 conventions:
  * list saved to docs/repo_queue_parts/batch14_list_2026-12-07.txt
  * dedupe against D:/OKTIMAS_REPOS clones and docs/oktimas_repo_queue.json
  * only TOTALLY NEW rows appended; status REGISTERED; every verification
    flag false (no fake DONE)
  * summary written to docs/repo_queue_parts/batch14_summary_2026-12-07.txt
  * queue backup before write
Usage: python scripts/batch14_register.py [--dry-run]
"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = [
    os.path.join(HERE, "docs", "repo_queue_parts", "batch14_list_part1_2026-12-07.txt"),
    os.path.join(HERE, "docs", "repo_queue_parts", "batch14_list_part2_2026-12-07.txt"),
]
LIST = os.path.join(HERE, "docs", "repo_queue_parts", "batch14_list_2026-12-07.txt")
SUMMARY = os.path.join(HERE, "docs", "repo_queue_parts", "batch14_summary_2026-12-07.txt")
QUEUE = os.path.join(HERE, "docs", "oktimas_repo_queue.json")
SOURCE_TAG = "docs/repo_queue_parts/batch14_list_2026-12-07"
D_ROOT = r"D:\OKTIMAS_REPOS"

ROW_RE = re.compile(r"^(\d+)\.\s+(.+?):\s*(https://github\.com/[\w\-\.]+/[\w\-\.]+)")


def merge_parts():
    out, seen = [], set()
    for p in PARTS:
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                line = line.rstrip("\n")
                if line.strip():
                    out.append(line)
    with open(LIST, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    return out


def parse_lines(lines):
    rows, unparsed = [], []
    for line in lines:
        m = ROW_RE.match(line.strip())
        if not m:
            unparsed.append(line)
            continue
        num = int(m.group(1))
        label = m.group(2).strip()
        url = m.group(3).strip().rstrip("/")
        path = url.split("github.com/", 1)[1]
        owner, _, name = path.partition("/")
        rows.append({
            "num": num,
            "label": label,
            "url": url,
            "path": path,
            "slug": (owner + "__" + name).lower(),
            "check": "(check karo)" in line.lower(),
        })
    rows.sort(key=lambda r: r["num"])
    return rows, unparsed


def main():
    dry = "--dry-run" in sys.argv
    lines = merge_parts()
    rows, unparsed = parse_lines(lines)

    queued = set()
    for e in json.load(open(QUEUE, encoding="utf-8")):
        queued.add((e.get("key") or "").lower())
        u = (e.get("url") or "").lower()
        if "github.com/" in u:
            queued.add(u.split("github.com/", 1)[1].rstrip("/").lower())

    cloned = set()
    if os.path.isdir(D_ROOT):
        cloned = {d.lower() for d in os.listdir(D_ROOT)}

    already_cloned, already_queued, new = [], [], []
    dup_numbers, dup_urls = [], []
    for r in rows:
        key = r["path"].lower()
        if key in queued:
            already_queued.append(r)
        elif r["slug"] in cloned:
            already_cloned.append(r)
        else:
            new.append(r)

    # duplicate rows inside the list itself
    seen = {}
    keep = []
    for r in new:
        k = r["path"].lower()
        if k in seen:
            dup_numbers.append((r["num"], r["label"], k, seen[k]))
            continue
        seen[k] = r["num"]
        keep.append(r)
    new = keep

    lines_out = []
    lines_out.append("Batch 14 (600-repo list) duplicate check — 2026-12-07")
    lines_out.append(
        "total=%d parsed=%d unparsed=%d already_cloned_D=%d already_queued=%d "
        "intra_list_duplicates=%d new=%d check_karo_flag=%d"
        % (len(lines), len(rows), len(unparsed), len(already_cloned),
           len(already_queued), len(dup_numbers), len(new),
           sum(1 for r in rows if r["check"]))
    )
    for title, group in (
        ("ALREADY IN MASTER QUEUE", already_queued),
        ("ALREADY CLONED ON D:", already_cloned),
        ("TOTALLY NEW (registered)", new),
    ):
        lines_out.append("")
        lines_out.append("== %s (%d) ==" % (title, len(group)))
        for r in group:
            lines_out.append("%d. %s -> %s" % (r["num"], r["label"], r["url"]))
    lines_out.append("")
    lines_out.append("== INTRA-LIST DUPLICATES (%d) ==" % len(dup_numbers))
    for num, label, key, first in dup_numbers:
        lines_out.append("%d. %s -> %s (dupe of #%d)" % (num, label, key, first))
    lines_out.append("")
    lines_out.append("== UNPARSED LINES (%d) ==" % len(unparsed))
    lines_out.extend(unparsed)

    with open(SUMMARY, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines_out) + "\n")

    if dry:
        print("DRY-RUN: new=%d queued=%d cloned=%d dupes=%d unparsed=%d"
              % (len(new), len(already_queued), len(already_cloned),
                 len(dup_numbers), len(unparsed)))
        return

    queue = json.load(open(QUEUE, encoding="utf-8"))
    backup = QUEUE.replace(".json", ".backup_before_batch14_2026-12-07.json")
    if not os.path.exists(backup):
        shutil.copy2(QUEUE, backup)
    before = len(queue)
    existing = {(e.get("key") or "").lower() for e in queue}
    maxid = max(e["queue_id"] for e in queue)
    added = 0
    for r in new:
        key = r["path"].lower()
        if key in existing:
            continue
        maxid += 1
        queue.append({
            "queue_id": maxid,
            "name": r["path"],
            "repo": r["path"],
            "url": r["url"],
            "key": r["path"],
            "sources": [{
                "source": SOURCE_TAG,
                "order": r["num"],
                "original_number": str(r["num"]),
                "note": "Batch 14 (600-repo list, user 2026-12-07); "
                        "clone blocked by disk (C 0.81GB / D 0.67GB free) — "
                        "clean-room/pip-adapter integration pattern",
            }],
            "status": "REGISTERED",
            "license_verified_this_pass": False,
            "upstream_code_vendored": False,
            "native_registered_verified": False,
            "tests_verified_this_pass": False,
            "docs_verified_this_pass": False,
            "sequential": True,
        })
        existing.add(key)
        added += 1

    assert all(isinstance(e.get("queue_id"), int) for e in queue)
    ids = [e["queue_id"] for e in queue]
    assert len(ids) == len(set(ids)), "duplicate queue_id"
    with open(QUEUE, "w", encoding="utf-8") as fh:
        json.dump(queue, fh, ensure_ascii=False, indent=1)
    print("before=%d added=%d after=%d" % (before, added, len(queue)))


if __name__ == "__main__":
    main()

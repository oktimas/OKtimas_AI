# -*- coding: utf-8 -*-
"""Recover docs/oktimas_repo_queue.json after a concurrent-write corrupt.

The file is a JSON array of entry objects. A crashed/racing writer left one or
more broken regions. This script walks the text character by character, tracks
JSON string state and bracket depth, and collects every top-level element of
the root array. Each collected element is validated with json.loads; valid ones
are kept, invalid ones are written to docs/repo_queue_broken_<ts>.txt and
dropped (never silently).

Usage:
    python -B scripts/recover_repo_queue.py            # analyze only
    python -B scripts/recover_repo_queue.py --write    # rewrite the queue
    python -B scripts/recover_repo_queue.py --write --merge-backup
"""
from __future__ import annotations

import datetime
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
QUEUE = os.path.join(DOCS, "oktimas_repo_queue.json")
BACKUP = os.path.join(DOCS, "oktimas_repo_queue.backup_before_urlcheck_2026-12-08.json")


def walk(text: str):
    """Yield (start, end) spans of depth-1 elements of the root array."""
    depth = 0
    in_str = False
    esc = False
    start = None
    spans = []
    for i, ch in enumerate(text):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch in "{[":
            depth += 1
            if depth == 2 and ch == "{":
                start = i
        elif ch in "}]":
            if depth == 2 and ch == "}":
                if start is not None:
                    spans.append((start, i + 1))
                    start = None
            depth -= 1
    return spans, depth, in_str


def main() -> int:
    write = "--write" in sys.argv
    merge = "--merge-backup" in sys.argv
    text = open(QUEUE, encoding="utf-8", newline="").read()
    print("file bytes: %d" % len(text))
    try:
        json.loads(text)
        print("already valid JSON - nothing to recover")
        return 0
    except Exception as exc:  # noqa: BLE001
        print("parse error:", exc)

    spans, depth, in_str = walk(text)
    print("top-level element spans found: %d | final depth: %d | open string: %s"
          % (len(spans), depth, in_str))

    good, bad = [], []
    for a, b in spans:
        blob = text[a:b]
        try:
            good.append(json.loads(blob))
        except Exception as exc:  # noqa: BLE001
            bad.append((a, b, str(exc), blob))

    print("valid entries: %d | broken entries: %d" % (len(good), len(bad)))
    if bad:
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(DOCS, "repo_queue_broken_%s.txt" % ts)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            for a, b, err, blob in bad:
                fh.write("=== offset %d-%d : %s ===\n%s\n\n" % (a, b, err, blob))
        print("broken blobs written:", os.path.relpath(path, BASE))
        for a, b, err, blob in bad[:3]:
            print("  BAD @%d: %s :: %s" % (a, err, blob[:160].replace("\n", " ")))

    keys = [e.get("key") or e.get("repo") for e in good if isinstance(e, dict)]
    print("unique keys: %d" % len(set(k for k in keys if k)))

    if merge and os.path.exists(BACKUP):
        backup = json.load(open(BACKUP, encoding="utf-8"))
        seen = set(k for k in keys if k)
        added = 0
        for e in backup:
            k = e.get("key") or e.get("repo")
            if k and k not in seen:
                good.append(e)
                seen.add(k)
                added += 1
        print("merged back %d entries from backup" % added)

    if not write:
        print("analyze only; pass --write to rewrite the queue")
        return 0

    payload = json.dumps(good, ensure_ascii=False, indent=1) + "\n"
    tmp = QUEUE + ".recover"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    try:
        os.replace(tmp, QUEUE)
    except PermissionError:
        with open(QUEUE, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(payload)
        os.remove(tmp)
    print("queue rewritten with %d entries" % len(good))
    return 0


if __name__ == "__main__":
    sys.exit(main())

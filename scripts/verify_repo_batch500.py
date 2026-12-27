# -*- coding: utf-8 -*-
"""Verify the 2026-12-09 batch: each row has a wave row + a bridge file.

Usage:
    python -B scripts/verify_repo_batch500.py            # report + gaps
    python -B scripts/verify_repo_batch500.py --json     # gaps as json rows
Exit 0 = every batch repo covered, 1 = gaps.
"""
from __future__ import annotations

import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

DOCS = os.path.join(BASE, "docs")
BRAIN = os.path.join(BASE, "brain")
QUEUE = os.path.join(DOCS, "oktimas_repo_queue.json")
SOURCE_TAG = os.environ.get("OKTIMAS_BATCH_TAG", "batch_user_500_2026-12-09")


def norm(repo):
    s = (repo or "").strip().lower()
    s = s.replace("https://github.com/", "").replace("http://github.com/", "")
    return s.strip("/ ")


def load_registry_rows():
    rows = []
    from brain.wave_repos_truth import REGISTRY  # noqa: WPS433
    for slug, meta in (REGISTRY or {}).items():
        rows.append((slug, norm(meta.get("repo")), meta.get("num")))
    return rows


def main():
    queue = json.load(open(QUEUE, encoding="utf-8"))
    batch = [e for e in queue
             if any(SOURCE_TAG in (s.get("source") or "") for s in (e.get("sources") or []))]
    rows = load_registry_rows()
    by_repo = {}
    for slug, repo, num in rows:
        if repo:
            by_repo[repo] = slug
    print("batch rows: %d | wave registry rows: %d" % (len(batch), len(rows)))

    gaps = []
    for e in batch:
        repo = (e.get("repo") or "").strip().lower()
        slug = by_repo.get(repo)
        if not slug:
            gaps.append({"queue_id": e.get("queue_id"), "name": e.get("name"),
                         "repo": e.get("repo"), "why": "no wave registry row", "slug": None})
            continue
        path = os.path.join(BRAIN, slug + "_integration.py")
        if not os.path.exists(path):
            gaps.append({"queue_id": e.get("queue_id"), "name": e.get("name"),
                         "repo": e.get("repo"), "why": "bridge file missing", "slug": slug})
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        if repo not in text.lower():
            gaps.append({"queue_id": e.get("queue_id"), "name": e.get("name"),
                         "repo": e.get("repo"), "why": "bridge points to other repo",
                         "slug": slug})

    print("covered: %d | gaps: %d" % (len(batch) - len(gaps), len(gaps)))
    for g in gaps[:30]:
        print("  %5s %-34s %-42s %s" % (g["queue_id"], (g["name"] or "")[:34],
                                        g["repo"], g["why"]))
    if "--json" in sys.argv:
        out = os.path.join(DOCS, "repo_batch500_gaps_%s.json" % (
            os.environ.get("OKTIMAS_BATCH_SLUG", "2026-12-09")))
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(gaps, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print("wrote docs/repo_batch500_gaps_2026-12-09.json")
    return 0 if not gaps else 1


if __name__ == "__main__":
    raise SystemExit(main())

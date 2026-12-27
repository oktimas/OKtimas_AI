# -*- coding: utf-8 -*-
"""Give every 2026-12-09 batch repo its own wave row + bridge.

Some batch repos share a slug with an older row, so the truth builder skipped
them. This script creates the missing bridges under a unique slug
(owner_repo, then _2, _3, ...) and appends their rows to
scripts/repo_catalog_truth.py, then rebuilds brain/wave_repos_truth.py.

Usage:
    python -B scripts/repair_repo_batch500.py --dry-run
    python -B scripts/repair_repo_batch500.py
"""
from __future__ import annotations

import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
for _p in (HERE, BASE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import build_repo_wave_151_300 as base  # noqa: E402
import build_repo_wave_truth as bwt  # noqa: E402
from brain import wave_repos_truth as wave  # noqa: E402

DOCS = os.path.join(BASE, "docs")
BRAIN = os.path.join(BASE, "brain")
QUEUE = os.path.join(DOCS, "oktimas_repo_queue.json")
SOURCE_TAG = os.environ.get("OKTIMAS_BATCH_TAG", "batch_user_500_2026-12-09")


def norm(repo):
    s = (repo or "").strip().lower()
    s = s.replace("https://github.com/", "").replace("http://github.com/", "")
    return s.strip("/ ")


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")
    s = re.sub(r"_+", "_", s)
    if not s or s[0].isdigit():
        s = "r_" + s
    return s


def covered(repo):
    for slug, meta in wave.REGISTRY.items():
        if norm(meta.get("repo")) != repo:
            continue
        path = os.path.join(BRAIN, slug + "_integration.py")
        if not os.path.exists(path):
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        if repo in text.lower():
            return True
    return False


def main():
    dry = "--dry-run" in sys.argv
    queue = json.load(open(QUEUE, encoding="utf-8"))
    batch = [e for e in queue
             if any(SOURCE_TAG in (s.get("source") or "") for s in (e.get("sources") or []))]
    print("batch rows: %d" % len(batch))

    catalog = importlib.import_module("scripts.repo_catalog_truth").CATALOG
    used_slugs = set(wave.REGISTRY.keys())
    used_slugs.update(row[2] for row in catalog)

    new_rows = []
    for e in batch:
        repo = norm(e.get("repo"))
        if not repo or covered(repo):
            continue
        cand_slug = slugify(repo.replace("/", "_"))
        slug = cand_slug
        n = 2
        while slug in used_slugs:
            slug = "%s_%d" % (cand_slug, n)
            n += 1
        used_slugs.add(slug)
        lic = e.get("license") or "unverified"
        name = (e.get("name") or repo.split("/")[-1]).replace("'", "")
        desc = "%s (license %s) - optional service/CLI adapter bridge with OKTIMAS memory." % (name, lic)
        new_rows.append((e.get("queue_id"), name, slug, repo, lic, "", "",
                         slug.upper() + "_URL", desc, "api"))

    print("rows needing their own bridge: %d" % len(new_rows))
    for r in new_rows[:10]:
        print("   %-5s %-34s %s" % (r[0], r[2], r[3]))
    if dry:
        print("dry run, nothing written")
        return 0

    created = 0
    for num, name, slug, repo, lic, pip, module, env, desc, kind in new_rows:
        path = os.path.join(BRAIN, slug + "_integration.py")
        if os.path.exists(path):
            continue
        text = base.render_py(num, name, slug, repo, lic, pip, module, env, desc, kind)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        created += 1

    rows = list(catalog) + new_rows
    bwt.write_catalog(rows)
    with open(bwt.WAVE_FILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(bwt.build_wave_module(rows))
    bwt.update_registry()
    print("bridges created: %d | wave rows: %d" % (created, len(rows)))
    print("rebuilt brain/wave_repos_truth.py + TOOLS block")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

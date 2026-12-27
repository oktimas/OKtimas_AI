# -*- coding: utf-8 -*-
"""Fill real licence data into the batch-14 gap bridges (2026-12-09).

`prepare_repo_batch500_truth.py` only forwards name/repo/status, so bridges
built from the truth list say "license unverified". The queue already holds the
API-verified licence for these 18 gap rows. This script writes that licence into
both the bridge docstring and the wave REGISTRY row, so the next
`build_repo_wave_truth.py` run keeps the corrected values.

Usage: python -B scripts/enrich_b14_gap_bridges.py [--dry-run]
"""
from __future__ import annotations

import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
DOCS = os.path.join(BASE, "docs")
BRAIN = os.path.join(BASE, "brain")
QUEUE = os.path.join(DOCS, "oktimas_repo_queue.json")
WAVE = os.path.join(BRAIN, "wave_repos_truth.py")


def main():
    dry = "--dry-run" in sys.argv
    queue = json.load(open(QUEUE, encoding="utf-8"))
    gap = [e for e in queue
           if any("batch14_gap" in (s.get("source") or "") for s in (e.get("sources") or []))]
    from brain.wave_repos_truth import REGISTRY
    def norm(repo):
        return ((repo or "").lower().replace("https://github.com/", "")
                .replace("http://github.com/", "").strip("/ "))

    by_repo = {}
    for slug, meta in REGISTRY.items():
        by_repo[norm(meta.get("repo"))] = slug

    wave_text = open(WAVE, encoding="utf-8").read()
    fixed = skipped = 0
    for e in gap:
        lic = e.get("license")
        if not lic:
            skipped += 1
            continue
        slug = by_repo.get(norm(e.get("repo")))
        if not slug:
            skipped += 1
            continue
        path = os.path.join(BRAIN, slug + "_integration.py")
        if os.path.exists(path):
            text = open(path, encoding="utf-8").read()
            new = text.replace("(license unverified)", "(license %s)" % lic)
            new = new.replace("License: unverified.", "License: %s." % lic)
            if new != text and not dry:
                with open(path, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(new)
        pattern = re.compile(r"^(\s*'%s': \{.*)$" % re.escape(slug), re.M)
        m = pattern.search(wave_text)
        if m:
            line = m.group(1)
            new_line = line.replace("'license': 'unverified'", "'license': %r" % lic)
            new_line = new_line.replace("license unverified", "license " + lic)
            if new_line != line:
                wave_text = wave_text[:m.start(1)] + new_line + wave_text[m.end(1):]
        fixed += 1
        print("  %-46s %-14s %s" % (e.get("repo"), lic, slug))
    if not dry:
        with open(WAVE, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(wave_text)
    print("licence rows fixed: %d | skipped (no license): %d" % (fixed, skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())

# -*- coding: utf-8 -*-
"""Batch shallow-clone driver for Hassan's CAD/CNC 690-list totally-new repos.

Adapted from scripts/batch_clone_911_new.py (proven pattern, 2026-12-07).
Reads batch_cad690_summary TOTALLY NEW section, shallow-clones each into
D:/OKTIMAS_REPOS/owner__name (list order, ek-ek), with:
  - disk guard: stop when D: free < MIN_FREE (400MB)
  - per-repo timeout, failure logged and skipped
  - append-only status log, resumable (skips dirs already cloned)
  - git env fixes from memory lessons (GCM hang prevention)
"""
import os
import re
import subprocess
import time
import shutil
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUMMARY = os.path.join(HERE, "docs", "repo_queue_parts", "batch_cad690_summary_2026-12-07.txt")
STATUS = os.path.join(HERE, "docs", "repo_queue_parts", "batch_cad690_clone_status_2026-12-07.txt")
# target/min-free env se override ho sakte hain:
#   CAD690_TARGET=C:\...\repos\cad690  CAD690_MIN_FREE_MB=700
D_ROOT = os.environ.get("CAD690_TARGET", r"D:\OKTIMAS_REPOS")
MIN_FREE = int(os.environ.get("CAD690_MIN_FREE_MB", "400")) * 2**20
GIT = r"C:\Program Files\Git\cmd\git.exe"
PER_REPO_TIMEOUT = 240  # seconds

ENV_FIX = {
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_ASKPASS": "echo",
    "GCM_INTERACTIVE": "never",
}


def load_new():
    txt = open(SUMMARY, encoding="utf-8").read()
    sec = txt.split("== TOTALLY NEW (")[1].split("==", 1)[1]
    rows = []
    for line in sec.splitlines():
        m = re.match(r"(\d+)\. (.+?) -> (https://github\.com/\S+)", line.strip())
        if m:
            url = m.group(3)
            owner, _, name = url.split("/github.com/")[1].partition("/")
            rows.append((int(m.group(1)), m.group(2), url,
                         (owner + "__" + name).lower()))
    rows.sort(key=lambda r: r[0])
    return rows


def free_bytes(d):
    return shutil.disk_usage(d).free


def main():
    rows = load_new()
    log = open(STATUS, "a", encoding="utf-8")
    log.write("\n== CAD690 RUN %s ==\n" % datetime.now(timezone.utc).isoformat())
    log.write("total_new=%d\n" % len(rows))
    log.flush()
    ok = skip = fail = 0
    for (num, label, url, slug) in rows:
        tgt = os.path.join(D_ROOT, slug)
        if os.path.isdir(tgt):
            if os.path.isdir(os.path.join(tgt, ".git")):
                log.write("%d SKIP already-cloned %s\n" % (num, slug))
            else:
                # D: par dir maujood hai (content present) magar .git missing —
                # pehle ka interrupted/copy run. Re-download waste hai; source
                # already hai, sirf git-metadata repair baad mein hoga.
                log.write("%d SKIP source-present-no-git %s\n" % (num, slug))
            skip += 1
            continue
        fr = free_bytes(D_ROOT)
        if fr < MIN_FREE:
            log.write("%d STOP disk-guard D: free=%.0fMB < 400MB\n" % (num, fr / 2**20))
            break
        env = dict(os.environ)
        env.update(ENV_FIX)
        cmd = [GIT, "clone", "--depth", "1", "--single-branch", url, tgt]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=PER_REPO_TIMEOUT, env=env)
            if r.returncode == 0:
                ok += 1
                log.write("%d OK %s\n" % (num, slug))
            else:
                fail += 1
                err = (r.stderr or "").strip().splitlines()
                log.write("%d FAIL %s rc=%d %s\n"
                          % (num, slug, r.returncode,
                             err[-1][:160] if err else "no stderr"))
                # partial clone kachra hatao
                if os.path.isdir(tgt):
                    shutil.rmtree(tgt, onerror=lambda *a: None)
        except subprocess.TimeoutExpired:
            fail += 1
            log.write("%d TIMEOUT %s (%ds)\n" % (num, slug, PER_REPO_TIMEOUT))
            if os.path.isdir(tgt):
                shutil.rmtree(tgt, onerror=lambda *a: None)
        log.flush()
    log.write("SUMMARY ok=%d skip=%d fail=%d D_free=%.0fMB\n"
              % (ok, skip, fail, free_bytes(D_ROOT) / 2**20))
    log.flush()
    print("CAD690 clone run: ok=%d skip=%d fail=%d" % (ok, skip, fail))


if __name__ == "__main__":
    main()

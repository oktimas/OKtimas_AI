# -*- coding: utf-8 -*-
"""Chunked clone runner (Hassan ka hukam 2026-12-20: 15-15GB chunks).

Clone list file format (one per line):
  slug -> https://github.com/owner/repo

Rules:
- 15GB chunk budget per run (measured via du of cloned dirs this run).
- Disk guard: stop drive if free < 700MB.
- Resumable: SKIP already-cloned.
- Timeout 240s per repo.
- Status appended to docs/repo_queue_parts/chunked_clone_<date>.txt
- Target: D:/OKTIMAS_REPOS first; if D: < chunk-safe free, fallback F:/OKTIMAS_REPOS.

Usage:
  python scripts/clone_chunked_2026-12-20.py <list_file> [--budget-gb 15]
"""
import os
import subprocess
import shutil
import sys
import datetime
import json

GIT = r"C:\Program Files\Git\cmd\git.exe"
CHUNK_BUDGET = 14.8 * 1024 * 1024 * 1024  # 15GB chunk (14.8 to keep MIN_FREE)
MIN_FREE = 700 * 1024 * 1024            # 700MB
# 15GB chunk partitions first (Hassan rule: 15-15GB storage mein kaam),
# D: as fallback (internal). 2026-12-20 fix: E: (30GB USB, ~15.5GB free)
# bhi chunk drive hai; free space ke hisaab se sabse zyada wala chunte hain.
TARGETS = os.environ.get(
    "CAD690_TARGETS",
    "E:/OKTIMAS_REPOS,P:/OKTIMAS_REPOS,Y:/OKTIMAS_REPOS,D:/OKTIMAS_REPOS",
).split(",")
import string


def free(d):
    try:
        return shutil.disk_usage(d).free
    except OSError:
        return 0


def dir_size(path):
    tot = 0
    for r, ds, fs in os.walk(path):
        ds[:] = [d for d in ds if d != ".git" or True]
        for f in fs:
            try:
                tot += os.path.getsize(os.path.join(r, f))
            except OSError:
                pass
    return tot


def parse_list(path):
    items = []
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or " -> " not in line:
            continue
        slug, url = line.split(" -> ", 1)
        items.append((slug.strip(), url.strip()))
    return items


def pick_target(used_this_run, budget):
    """Pehla target jisme MIN_FREE se zyada jagah ho (TARGETS order).

    Return (base, effective_budget_remaining) ya (None, 0).
    2026-12-20: E: ko pehle rakha — P:/Y: USB drives ka listdir/disk_usage
    kabhi kabhi stall ho jata hai jab concurrent clone processes chal rahe
    hon. Order hi priority hai; sab drives ka free measure nahi karte
    (sirf pehle jisme MIN_FREE se zyada ho).
    """
    budget_left = budget - used_this_run
    if budget_left <= 0:
        return None, 0
    for base in TARGETS:
        try:
            os.makedirs(base, exist_ok=True)
        except OSError as ex:
            print("WARN drive unavailable:", base, ex)
            continue
        fr = free(base)
        if fr > MIN_FREE:
            eff = min(budget_left, fr - MIN_FREE) - 50 * 1024 * 1024
            if eff > 0:
                return base, eff
    return None, 0


def main():
    list_file = sys.argv[1]
    budget = CHUNK_BUDGET
    if "--budget-gb" in sys.argv:
        budget = int(float(sys.argv[sys.argv.index("--budget-gb") + 1]) * 1e9)
    items = parse_list(list_file)
    # Skip index: koi upfront drive listdir NAHI (2026-12-20 — USB drives ka
    # listdir hang ho jata tha). Skip per-repo dest check se hota hai:
    # dest dir + .git maujood = already cloned; dir bina .git = chhodo.
    idx = {}
    date = datetime.date.today().isoformat()
    status_path = os.path.join("docs", "repo_queue_parts",
                               "chunked_clone_%s.txt" % date)
    ok = skip = fail = 0
    used = 0
    stopped = None
    # line-buffered: progress har line par turant disk par (pehle buffered
    # tha — hang/kill par status file khaali dikhti thi).
    with open(status_path, "a", encoding="utf-8", buffering=1) as log:
        log.write("== CHUNK RUN %s ==\n" % datetime.datetime.now().isoformat())
        log.write("list=%s items=%d budget=%.1fGB targets=%s\n"
                  % (list_file, len(items), budget / 1e9, ",".join(TARGETS)))
        log.flush()
        for i, (slug, url) in enumerate(items, 1):
            if used >= budget:
                stopped = ("chunk-15gb-full", i)
                log.write("%d STOP chunk-full used=%.2fGB\n" % (i, used / 1e9))
                break
            if idx.get(slug.lower()):
                skip += 1
                log.write("%d SKIP already-cloned (any home) %s\n" % (i, slug))
                continue
            base, eff = pick_target(used, budget)
            if base is None or eff <= 0:
                stopped = ("chunk-budget-or-disk", i)
                log.write("%d STOP chunk/disk-guard used=%.2fGB\n" % (i, used / 1e9))
                break
            # org__repo naming — D:/OKTIMAS_REPOS ke 2839 existing dirs jaisa
            dest = os.path.join(base, slug.replace("/", "__"))
            if os.path.isdir(dest):
                skip += 1
                has_git = os.path.isdir(os.path.join(dest, ".git"))
                log.write("%d SKIP %s %s\n" % (
                    i, "already-cloned" if has_git else "dir-exists-no-git",
                    slug))
                continue
            try:
                r = subprocess.run(
                    [GIT, "clone", "--depth", "1", "--single-branch", url, dest],
                    capture_output=True, text=True, timeout=240)
                if r.returncode == 0:
                    ok += 1
                    sz = dir_size(dest)
                    used += sz
                    idx[slug.lower()] = True
                    log.write("%d OK %s %.1fMB (run_total=%.2fGB base=%s)\n"
                              % (i, slug, sz / 1e6, used / 1e9, base))
                else:
                    fail += 1
                    err = (r.stderr or r.stdout or "")[-200:].replace("\n", " ")
                    log.write("%d FAIL %s rc=%d %s\n" % (i, slug, r.returncode, err))
                    if os.path.isdir(dest):
                        shutil.rmtree(dest, ignore_errors=True)
            except subprocess.TimeoutExpired:
                fail += 1
                log.write("%d TIMEOUT 240s %s\n" % (i, slug))
                if os.path.isdir(dest):
                    shutil.rmtree(dest, ignore_errors=True)
        log.write("== CHUNK RUN END ok=%d skip=%d fail=%d used=%.2fGB%s ==\n"
                  % (ok, skip, fail, used / 1e9,
                     " stop=%s" % (stopped,) if stopped else ""))
        log.flush()
    print(json.dumps({"ok": ok, "skip": skip, "fail": fail,
                      "used_gb": round(used / 1e9, 2), "stopped": stopped}))


if __name__ == "__main__":
    main()

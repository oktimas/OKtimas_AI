# -*- coding: utf-8 -*-
"""Batch clone: 500-list (2026-12-24) -> T:/OKTIMAS_REPOS/<owner>__<name>.

Resumable: jo dir .git ke sath maujood hai skip. Status CSV:
docs/repo_queue_parts/batch_500_clone_status_2026-12-24.txt
Env: CLONE500_TARGET (default T:/OKTIMAS_REPOS), CLONE500_MIN_FREE_MB (500),
     CLONE500_WORKERS (6), CLONE500_TIMEOUT_S (900)
"""
import concurrent.futures as cf
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(HERE, "docs", "repo_queue_parts", "batch_500_list_2026-12-24.txt")
STATUS = os.path.join(HERE, "docs", "repo_queue_parts", "batch_500_clone_status_2026-12-24.txt")
TARGET = os.environ.get("CLONE500_TARGET", "T:/OKTIMAS_REPOS")
MIN_FREE_MB = int(os.environ.get("CLONE500_MIN_FREE_MB", "500"))
WORKERS = int(os.environ.get("CLONE500_WORKERS", "6"))
TIMEOUT = int(os.environ.get("CLONE500_TIMEOUT_S", "900"))

GIT_ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo",
               GCM_INTERACTIVE="never")

def free_mb():
    p = TARGET[:2] + os.sep if TARGET[1] == ":" else TARGET
    try:
        u = shutil.disk_usage(p)
        return u.free // (1024 * 1024)
    except OSError:
        return -1  # drive disconnect -> guard STOP

def wait_for_drive(max_wait=120):
    import time
    for _ in range(int(max_wait / 5)):
        if free_mb() >= 0:
            return True
        time.sleep(5)
    return free_mb() >= 0


def load_slugs():
    out, seen = [], set()
    for line in open(LIST, encoding="utf-8"):
        m = re.search(r"github\.com/([^/\s]+)/([^/\s#?]+)", line)
        if not m:
            continue
        s = (m.group(1) + "/" + m.group(2)).rstrip("/")
        if s.lower() not in seen:
            seen.add(s.lower())
            out.append(s)
    return out

def dir_for(slug):
    return os.path.join(TARGET, slug.replace("/", "__"))

def clone_one(slug):
    d = dir_for(slug)
    if os.path.isdir(os.path.join(d, ".git")):
        files = [f for f in os.listdir(d) if f != ".git"] if os.path.isdir(d) else []
        if files:
            return slug, "SKIP", "already-cloned"
    if free_mb() < MIN_FREE_MB:
        if free_mb() == -1 and wait_for_drive(120):
            pass  # drive wapas aa gaya
        if free_mb() < MIN_FREE_MB:
            return slug, "STOP", ("drive-gone" if free_mb() == -1 else "low-disk")
    if os.path.isdir(d):
        shutil.rmtree(d, ignore_errors=True)
    try:
        r = subprocess.run(["git", "clone", "--depth", "1", "--quiet",
                            "https://github.com/" + slug, d],
                           capture_output=True, timeout=TIMEOUT, env=GIT_ENV)
        if r.returncode == 0:
            return slug, "OK", ""
        err = r.stderr.decode(errors="replace").strip().replace("\n", " ")[:160]
        shutil.rmtree(d, ignore_errors=True)
        return slug, "FAIL", err
    except subprocess.TimeoutExpired:
        shutil.rmtree(d, ignore_errors=True)
        return slug, "FAIL", "timeout"
    except Exception as e:
        shutil.rmtree(d, ignore_errors=True)
        return slug, "FAIL", str(e)[:160]

def main():
    os.makedirs(TARGET, exist_ok=True)
    slugs = load_slugs()
    print("target:", TARGET, "| slugs:", len(slugs), flush=True)
    done = {}
    stop = False
    with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(clone_one, s): s for s in slugs}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            try:
                slug, st, note = fut.result()
            except Exception as exc:
                slug, st, note = "?", "FAIL", str(exc)[:80]
            done[slug] = (st, note)
            if st == "STOP":
                stop = True
            if i % 25 == 0 or st in ("OK", "FAIL"):
                print("progress %d/%d | last: %s %s %s" % (i, len(slugs), st, slug, note[:60]), flush=True)
    counts = {"OK": 0, "SKIP": 0, "FAIL": 0, "STOP": 0}
    with open(STATUS, "w", encoding="utf-8") as f:
        for s in slugs:
            st, note = done.get(s, ("UNKNOWN", ""))
            if st in counts: counts[st] += 1
            f.write("%s %s | %s\n" % (st, s, note))
    print("DONE", counts, "| free MB:", free_mb(), flush=True)

if __name__ == "__main__":
    main()

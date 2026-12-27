# -*- coding: utf-8 -*-
"""Batch shallow-clone driver for Hassan's 911-list new repos (2026-12-07).

Reads batch_911_summary's TOTALLY NEW section, shallow-clones each into
D:/OKTIMAS_REPOS/owner__name (list order, ek-ek), with:
  - disk guard: stop when D: free < MIN_FREE
  - per-repo timeout, failure logged and skipped
  - append-only status log, resumable (skips dirs already cloned)
"""
import os
import re
import subprocess
import sys
import time
import shutil
from datetime import datetime, timezone

SUMMARY = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\repo_queue_parts\batch_911_summary_2026-12-07.txt"
STATUS = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\repo_queue_parts\batch_911_clone_status_2026-12-07.txt"
import os as _os
D_ROOT = _os.environ.get("CLONE911_TARGET", r"D:\OKTIMAS_REPOS")
import os as _os
MIN_FREE = int(_os.environ.get('CLONE911_MIN_FREE_MB', '200')) * 2**20  # env-overridable guard
GIT = r"C:\Program Files\Git\cmd\git.exe"
PER_REPO_TIMEOUT = 240  # seconds


def load_new():
    txt = open(SUMMARY, encoding="utf-8").read()
    sec = txt.split("== TOTALLY NEW (")[1]
    sec = sec.split("==", 1)[1]
    rows = []
    for line in sec.splitlines():
        m = re.match(r"(\d+)\. (.+?) -> (https://github\.com/\S+)", line.strip())
        if m:
            url = m.group(3)
            owner, _, name = url.split("/github.com/")[1].partition("/")
            rows.append((int(m.group(1)), m.group(2), url,
                         (owner + "__" + name).lower()))
    return rows


def free_bytes(d):
    return shutil.disk_usage(d).free


def main():
    rows = load_new()
    log = open(STATUS, "a", encoding="utf-8")
    log.write("\n== RUN %s ==\n" % datetime.now(timezone.utc).isoformat())
    log.write("total_new=%d\n" % len(rows))
    log.flush()
    ok = skip = fail = 0
    for (num, label, url, slug) in rows:
        tgt = os.path.join(D_ROOT, slug)
        if os.path.isdir(tgt) and os.path.isdir(os.path.join(tgt, ".git")):
            log.write("%d SKIP already-cloned %s\n" % (num, slug))
            skip += 1
            continue
        fr = free_bytes(_os.environ.get("CLONE911_GUARD_DRIVE", "D:") + chr(92))
        if fr < MIN_FREE:
            log.write("%d STOP disk-guard free=%.0fMB < 400MB\n" % (num, fr / 2**20))
            print("STOP: disk guard at repo #%d (%s), free=%.0fMB" % (num, slug, fr / 2**20))
            break
        t0 = time.time()
        try:
            r = subprocess.run(
                [GIT, "clone", "--depth", "1", "--single-branch", url, tgt],
                capture_output=True, text=True, timeout=PER_REPO_TIMEOUT)
            if r.returncode == 0:
                ok += 1
                log.write("%d OK %.0fs %s\n" % (num, time.time() - t0, slug))
            else:
                fail += 1
                err = (r.stderr or r.stdout or "").strip().splitlines()
                log.write("%d FAIL rc=%d %s :: %s\n"
                          % (num, r.returncode, slug,
                             err[-1][:160] if err else "?"))
                if os.path.isdir(tgt):
                    try:
                        shutil.rmtree(tgt, onerror=_rm_err)
                    except Exception:
                        pass
        except subprocess.TimeoutExpired:
            fail += 1
            log.write("%d TIMEOUT %ds %s\n" % (num, PER_REPO_TIMEOUT, slug))
            if os.path.isdir(tgt):
                try:
                    shutil.rmtree(tgt, onerror=_rm_err)
                except Exception:
                    pass
        except Exception as e:
            fail += 1
            log.write("%d ERROR %s :: %s\n" % (num, slug, str(e)[:160]))
        log.flush()
        if ok % 10 == 0:
            log.flush()
    log.write("== RUN END ok=%d skip=%d fail=%d ==\n" % (ok, skip, fail))
    log.close()
    print("DONE ok=%d skip=%d fail=%d" % (ok, skip, fail))


def _rm_err(fn, path, exc):
    try:
        os.chmod(path, 0o666)
        fn(path)
    except Exception:
        pass


if __name__ == "__main__":
    main()

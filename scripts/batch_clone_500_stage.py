# -*- coding: utf-8 -*-
"""500-list clone via local staging -> TeraBox T: (network FS safe).

T: ek network drive hai (//server/TeraBox Drive) — git direct wahan flaky
hota hai (chmod/lock/unlink failures). Is liye:
  1. shallow clone LOCAL temp (C:/Users/Ibm/AppData/Local/Temp/clone_stage)
  2. robocopy /MIR stage -> T:/OKTIMAS_REPOS/<owner>__<name>
  3. stage delete, agla repo
Sequential, resumable (T: par non-empty dir maujood ho to skip).
Status: docs/repo_queue_parts/batch_500_stage_status_2026-12-24.txt (append).

Env: STAGE500_TARGET (T:/OKTIMAS_REPOS), STAGE500_STAGE (temp dir),
     STAGE500_MIN_FREE_C_MB (400), STAGE500_TIMEOUT_S (600)
"""
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(HERE, "docs", "repo_queue_parts", "batch_500_list_2026-12-24.txt")
STATUS = os.path.join(HERE, "docs", "repo_queue_parts", "batch_500_stage_status_2026-12-24.txt")
TARGET = os.environ.get("STAGE500_TARGET", "T:/OKTIMAS_REPOS")
STAGE = os.environ.get("STAGE500_STAGE",
                       os.path.join(os.environ.get("TEMP", "."), "clone_stage_500"))
MIN_FREE_C_MB = int(os.environ.get("STAGE500_MIN_FREE_C_MB", "400"))
TIMEOUT = int(os.environ.get("STAGE500_TIMEOUT_S", "600"))

GIT_ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo",
               GCM_INTERACTIVE="never")
ROBOCOPYS = None
for cand in (r"C:\Windows\System32\robocopy.exe", "robocopy"):
    if cand == "robocopy" or os.path.isfile(cand):
        ROBOCOPYS = cand
        break


def free_c_mb():
    try:
        return shutil.disk_usage("C:\\").free // (1024 * 1024)
    except OSError:
        return 0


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


def t_dir(slug):
    return TARGET.rstrip("/") + "/" + slug.replace("/", "__")


def already_on_t(slug):
    d = t_dir(slug)
    try:
        if not os.path.isdir(d):
            return False
        files = [f for f in os.listdir(d) if f != ".git"]
        return bool(files)
    except OSError:
        return False  # drive blip -> clone karega, overwrite theek


def log(line):
    with open(STATUS, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def main():
    os.makedirs(STAGE, exist_ok=True)
    slugs = load_slugs()
    print("target:", TARGET, "| slugs:", len(slugs), "| stage:", STAGE, flush=True)
    counts = {"OK": 0, "SKIP": 0, "FAIL": 0, "LOWDISK": 0}
    for i, slug in enumerate(slugs, 1):
        if already_on_t(slug):
            counts["SKIP"] += 1
            continue
        if free_c_mb() < MIN_FREE_C_MB:
            print("STOP low-disk C:", free_c_mb(), "MB at", slug, flush=True)
            counts["LOWDISK"] += (len(slugs) - i + 1)
            break
        dirname = slug.replace("/", "__")
        sdir = os.path.join(STAGE, dirname)
        if os.path.isdir(sdir):
            shutil.rmtree(sdir, ignore_errors=True)
        try:
            r = subprocess.run(
                ["git", "clone", "--depth", "1", "--quiet",
                 "https://github.com/" + slug, sdir],
                capture_output=True, timeout=TIMEOUT, env=GIT_ENV)
            if r.returncode != 0:
                err = r.stderr.decode(errors="replace").strip().replace("\n", " ")[:140]
                print("FAIL %s | %s" % (slug, err), flush=True)
                log("FAIL %s | %s" % (slug, err))
                counts["FAIL"] += 1
                continue
        except subprocess.TimeoutExpired:
            print("FAIL %s | timeout" % slug, flush=True)
            log("FAIL %s | timeout" % slug)
            counts["FAIL"] += 1
            shutil.rmtree(sdir, ignore_errors=True)
            continue
        # copy to T: via robocopy (network-safe; retry on blip/timeout)
        dest = os.path.normpath(t_dir(slug))
        copied = False
        last_err = ""
        for attempt in range(1, 4):
            try:
                rc = subprocess.run([ROBOCOPYS, os.path.normpath(sdir), dest, "/MIR",
                                     "/R:1", "/W:2", "/NFL", "/NDL", "/NP", "/NJH",
                                     "/NJS", "/ns", "/nc"],
                                    capture_output=True, timeout=300)
                if rc.returncode <= 7:
                    copied = True
                    break
                last_err = "robocopy rc=%d" % rc.returncode
            except subprocess.TimeoutExpired:
                last_err = "robocopy timeout(300s) try%d" % attempt
            except OSError as exc:
                last_err = "robocopy OSError: %s" % str(exc)[:60]
            # drive blip? wait for T: wapas aaye
            time.sleep(5)
        if copied:
            print("OK %s" % slug, flush=True)
            log("OK %s" % slug)
            counts["OK"] += 1
        else:
            print("FAIL %s | %s" % (slug, last_err), flush=True)
            log("FAIL %s | %s" % (slug, last_err))
            counts["FAIL"] += 1
        shutil.rmtree(sdir, ignore_errors=True)
        if i % 25 == 0:
            print("progress %d/%d %s" % (i, len(slugs), counts), flush=True)
    print("DONE", counts, "| free C MB:", free_c_mb(), flush=True)


if __name__ == "__main__":
    main()

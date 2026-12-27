# -*- coding: utf-8 -*-
"""Repair broken .git-only memory clones on F: (2026-12-20).

Har broken dir ke liye:
1. `git checkout -f HEAD` — agar objects poore hain to working tree wapas.
2. Fail -> dir ko F:/_quarantine_broken_memory/ par MOVE (delete nahi) ->
   fresh shallow clone (900s timeout, sequential).

Env: MEMREPAIR_TARGET (default F:/OKTIMAS_EMPIRE/memory)
Resumable: jo dirs theek ho gaye wo skip.
"""
import json
import os
import shutil
import subprocess

GIT = r"C:\Program Files\Git\cmd\git.exe"
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo",
           GCM_INTERACTIVE="never")
TARGET = os.environ.get("MEMREPAIR_TARGET", "F:/OKTIMAS_EMPIRE/memory")
QUAR = os.path.join(os.path.dirname(TARGET), "_quarantine_broken_memory")
TIMEOUT = int(os.environ.get("MEMREPAIR_TIMEOUT_S", "900"))

broken = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "_memoryf_broken_dirs.json"), encoding="utf-8"))

def is_broken(d):
    p = os.path.join(TARGET, d)
    if not os.path.isdir(p):
        return False  # gayab — pehle se handle
    files = [f for f in os.listdir(p) if f != ".git"]
    return os.path.isdir(os.path.join(p, ".git")) and not files

def clone_url(d):
    return "https://github.com/" + d.replace("__", "/", 1)

ok = still = quarantined = recloned = failed = 0
for d in broken:
    if not is_broken(d):
        ok += 1
        continue
    p = os.path.join(TARGET, d)
    # 1: checkout repair
    try:
        r = subprocess.run([GIT, "-C", p, "checkout", "-f", "HEAD"],
                           capture_output=True, timeout=300, env=ENV)
        files = [f for f in os.listdir(p) if f != ".git"]
        if r.returncode == 0 and files:
            ok += 1
            print("REPAIRED", d)
            continue
    except Exception:
        pass
    # 2: quarantine + re-clone
    os.makedirs(QUAR, exist_ok=True)
    qdest = os.path.join(QUAR, d)
    try:
        shutil.move(p, qdest)
    except Exception as e:
        print("MOVE-FAIL", d, str(e)[:60])
        still += 1
        continue
    try:
        r = subprocess.run([GIT, "clone", "--depth", "1", clone_url(d), p],
                           capture_output=True, timeout=TIMEOUT, env=ENV)
        files = [f for f in os.listdir(p) if f != ".git"] if os.path.isdir(p) else []
        if r.returncode == 0 and files:
            recloned += 1
            print("RECLONED", d)
        else:
            err = (r.stderr or b"").decode(errors="ignore")[-80:]
            print("CLONE-FAIL", d, err.replace("\n", " "))
            failed += 1
    except Exception as e:
        print("CLONE-TIMEOUT", d, str(e)[:60])
        failed += 1

print("SUMMARY ok=%d(repaired) recloned=%d fail=%d move-fail=%d already-ok=%d"
      % (ok, recloned, failed, still, ok))

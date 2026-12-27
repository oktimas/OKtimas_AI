# -*- coding: utf-8 -*-
"""Auto-resume loop: 500-list store on T: (2026-12-24).

TeraBox Drive auth token (jsToken) kabhi kabhi missing/expired ho jata hai
aur mount flap karta hai. Ye loop:
  1. state se dekhta hai remaining count
  2. T: write probe (chhoti file) — fail par 30s sleep, phir dobara
  3. probe OK -> store_500_1224_v2.py --max-seconds 240 chalata hai
  4. repeat jab tak remaining == 0

Log: docs/repo_queue_parts/store_500_resume_loop_2026-12-24.txt
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(HERE, "repo_sync", "state",
                     "clone_500_1224_state.json")
STORE_DIR = "T:/OKTIMAS_REPOS_500_1224"
SCRIPT = os.path.join(HERE, "scripts", "store_500_1224_v2.py")
LOGF = os.path.join(HERE, "docs", "repo_queue_parts",
                    "store_500_resume_loop_2026-12-24.txt")
PY = r"C:\Python315\python.exe"


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        with open(LOGF, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def remaining():
    try:
        d = json.load(open(STATE, encoding="utf-8"))
        repos = d.get("repos", {})
        done = sum(1 for v in repos.values()
                   if isinstance(v, dict) and
                   v.get("status") in ("stored", "existing", "excluded",
                                       "missing_upstream"))
        return 500 - done
    except Exception:
        return 500


def probe_write():
    """Chhoti file T: par likh ke visibility check."""
    try:
        if not os.path.isdir(STORE_DIR):
            return False
        p = STORE_DIR + "/_probe_w.txt"
        with open(p, "w") as f:
            f.write("probe %s" % time.time())
        for _ in range(8):
            time.sleep(1)
            if os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass
                return True
        return False
    except OSError:
        return False


def main():
    rd = os.path.join(HERE, "docs", "repo_queue_parts")
    os.makedirs(rd, exist_ok=True)
    log("=== resume loop start === remaining=%d" % remaining())
    fails = 0
    while True:
        rem = remaining()
        if rem <= 0:
            log("ALL DONE — remaining=0")
            break
        if not probe_write():
            fails += 1
            log("probe fail (#%d) remaining=%d — waiting 30s" % (fails, rem))
            time.sleep(30)
            continue
        log("probe OK — running store window (remaining=%d)" % rem)
        try:
            with open(LOGF.replace(".txt", "_out.log"), "a",
                      encoding="utf-8") as out:
                r = subprocess.run(
                    [PY, "-X", "utf8", "-u", SCRIPT,
                     "--max-seconds", "240"],
                    cwd=HERE, stdout=out, stderr=out, timeout=1200)
            log("window rc=%d remaining_now=%d" % (r.returncode, remaining()))
        except subprocess.TimeoutExpired:
            log("window timeout — continuing")
        except Exception as ex:  # noqa: BLE001
            log("window err %s" % str(ex)[:120])
        time.sleep(5)


if __name__ == "__main__":
    main()

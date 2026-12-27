# -*- coding: utf-8 -*-
"""Temp cleanup — Hassan ki ijazat 2026-12-07 ("ha shuro karo").

Sirf clearly-safe categories delete hongi (kuch aur nahi):
  1) C:/Users/Ibm/AppData/Local/Temp/opencode  (purane agent sessions ka temp)
  2) C:/Users/Ibm/AppData/Local/Temp/WinGet    (installer cache — re-downloadable)
  3) Temp root + subtree ki >7 din purani files
NAHI chheda jayega: dsh-workspace-changes-* (zcode apne snapshots),
scoped_dir* (browser chal raha ho sakta hai), koi bhi locked file.

Append-only manifest: logs/temp_cleanup_2026-12-07.txt (audit trail).
Koi Recycle Bin nahi (approved), koi project file nahi, koi dobara-nahi
banne wali config nahi — sirf disposable temp.
"""
import os
import shutil
import time
from datetime import datetime, timezone

TEMP = r"C:\Users\Ibm\AppData\Local\Temp"
MANIFEST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "logs", "temp_cleanup_2026-12-07.txt")
NOW = time.time()
freed = 0
deleted = 0
skipped = 0
errors = 0


def log(line):
    with open(MANIFEST, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def try_remove(path):
    global freed, deleted, skipped, errors
    try:
        sz = os.path.getsize(path)
        os.remove(path)
        freed += sz
        deleted += 1
        return True
    except FileNotFoundError:
        return True
    except PermissionError:
        skipped += 1
        return False
    except OSError:
        errors += 1
        return False


def main():
    log("== TEMP CLEANUP RUN %s ==" % datetime.now(timezone.utc).isoformat())
    log("approved by Hassan (2026-12-07): opencode/ + WinGet/ + >7d files; "
        "dsh-workspace-changes-* aur scoped_dir* EXCLUDED")

    def delete_tree(base):
        for root, dirs, files in os.walk(base):
            for f in files:
                try_remove(os.path.join(root, f))

    t0 = time.time()
    for sub in ("opencode", "WinGet"):
        p = os.path.join(TEMP, sub)
        if os.path.isdir(p):
            delete_tree(p)
            # khaali dirs bhi hatao (opencode poori tarah stale hai)
            try:
                shutil.rmtree(p, onerror=lambda *a: None)
            except OSError:
                pass
            log("%s/ cleaned" % sub)

    # >7d purani files, poori Temp subtree mein
    for root, dirs, files in os.walk(TEMP):
        # protected categories skip
        top = os.path.relpath(root, TEMP).split(os.sep)[0]
        if top.startswith("dsh-workspace-changes-") or top.startswith("scoped_dir"):
            dirs[:] = []
            continue
        for f in files:
            p = os.path.join(root, f)
            try:
                age = (NOW - os.stat(p).st_mtime) / 86400
            except OSError:
                continue
            if age >= 7:
                try_remove(p)
    log("done in %.1fs: deleted=%d skipped=%d errors=%d freed=%.1f MB"
        % (time.time() - t0, deleted, skipped, errors, freed / 2**20))
    import shutil as sh
    log("C: free after = %.2f GB" % (sh.disk_usage("C:").free / 2**30))
    print("deleted=%d skipped=%d errors=%d freed=%.1f MB"
          % (deleted, skipped, errors, freed / 2**20))
    print("C: free after = %.2f GB" % (sh.disk_usage("C:").free / 2**30))


if __name__ == "__main__":
    main()

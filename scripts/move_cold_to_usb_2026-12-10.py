# -*- coding: utf-8 -*-
"""Move chosen folders to USB, verify, then leave a junction behind.

Nothing is deleted until the copy is verified (same file count, same bytes).
Usage:  python -B scripts/move_cold_to_usb_2026-12-10.py [item ...]

User order 2026-12-18: Qoder, Xiaomi MiMo AI (.mimocode) and the other
protected apps in brain/data/c_apps_protected.json MUST stay on C:, so their
items were removed from ITEMS below.
"""
import os
import subprocess
import sys
import time

DEST_ROOT = r"F:\OKTIMAS_FROM_C\cold_2026-12-10"

ITEMS = {
    # name: source path
    "copilot": r"C:\Users\Ibm\.copilot",
    "codex": r"C:\Users\Ibm\.codex",
    "trae": r"C:\Users\Ibm\.trae",
    "gemini": r"C:\Users\Ibm\.gemini",
    "dotlocal": r"C:\Users\Ibm\.local",
    "githubdesktop": r"C:\Users\Ibm\AppData\Local\GitHubDesktop",
    "screenrec": r"C:\Users\Ibm\AppData\Local\StreamingVideoProvider",
    "hermes": r"C:\Users\Ibm\AppData\Local\hermes",
}

GB = 1073741824.0


def walk_stats(path):
    files = 0
    total = 0
    for root, _d, names in os.walk(path):
        for n in names:
            files += 1
            try:
                total += os.path.getsize(os.path.join(root, n))
            except OSError:
                pass
    return files, total


def is_junction(path):
    try:
        st = os.lstat(path)
    except OSError:
        return False
    return bool(getattr(st, "st_file_attributes", 0) & 0x400)


def log(msg, fh):
    line = "%s %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    fh.write(line + "\n")
    fh.flush()


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def main(names):
    os.makedirs(DEST_ROOT, exist_ok=True)
    logpath = "docs/move_cold_to_usb_2026-12-10.log"
    with open(logpath, "a", encoding="utf-8") as fh:
        log("=== START %s items=%s" % (time.strftime("%Y-%m-%d"), ",".join(names)), fh)
        for name in names:
            src = ITEMS[name]
            dst = os.path.join(DEST_ROOT, name)
            if is_junction(src):
                log("SKIP %s (already a junction)" % name, fh)
                continue
            if not os.path.isdir(src):
                log("SKIP %s (missing)" % name, fh)
                continue
            sfiles, sbytes = walk_stats(src)
            log("COPY %s -> %s  (%.2f GB, %d files)" % (name, dst, sbytes / GB, sfiles), fh)
            rc, out = run(["robocopy", src, dst, "/E", "/J", "/R:1", "/W:1",
                           "/NFL", "/NDL", "/NP"])
            log("  robocopy rc=%s" % rc, fh)
            if rc >= 8:
                log("  FAIL copy %s; source kept\n%s" % (name, out[-2000:]), fh)
                continue
            dfiles, dbytes = walk_stats(dst)
            log("  verify: src %d files / %d bytes | usb %d files / %d bytes"
                % (sfiles, sbytes, dfiles, dbytes), fh)
            if dfiles != sfiles or dbytes != sbytes:
                log("  FAIL verify %s; source kept (mismatch)" % name, fh)
                continue
            log("  verified. Removing source %s" % src, fh)
            rc2, out2 = run(["cmd", "/c", "rmdir", "/s", "/q", src])
            if os.path.isdir(src) and not is_junction(src):
                log("  FAIL remove %s; junction not made (data safe on USB)\n%s"
                    % (name, out2[-1000:]), fh)
                continue
            rc3, out3 = run(["cmd", "/c", "mklink", "/J", src, dst])
            if os.path.isdir(src) and is_junction(src):
                log("  OK %s -> %s" % (src, dst), fh)
            else:
                log("  FAIL junction %s\n%s" % (name, out3[-1000:]), fh)
            try:
                free = subprocess.run(
                    ["powershell.exe", "-NoProfile", "-Command",
                     "(Get-Volume -DriveLetter C).SizeRemaining/1GB"],
                    capture_output=True, text=True).stdout.strip()
                log("  C: free now %s GB" % free, fh)
            except Exception:
                pass
        log("=== DONE", fh)
    return 0


if __name__ == "__main__":
    args = sys.argv[1:] or ["copilot", "codex", "trae", "gemini",
                            "dotlocal", "githubdesktop", "screenrec"]
    bad = [a for a in args if a not in ITEMS]
    if bad:
        print("unknown item(s): %s" % bad)
        sys.exit(2)
    sys.exit(main(args))

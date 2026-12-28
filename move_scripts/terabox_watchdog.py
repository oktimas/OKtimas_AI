# -*- coding: utf-8 -*-
"""TeraBox mount watchdog: keeps T: writable and recovers from flapping/token expiry.

Runs in a loop. Checks every 30s:
  - T: write probe
  - mount.log for jsToken/DNS/context-canceled/mount errors
On failure: flush DNS, clean rclone spool, restart mount, verify.
Writes D:/_move_logs/terabox_watchdog.log.
"""
import os, sys, time, subprocess

sys.path.insert(0, "D:/_move_logs")
import tmove  # noqa

LOGS = "D:/_move_logs"
LOG = LOGS + "/terabox_watchdog.log"
PY = r"C:\Python315\python.exe"


def log(m):
    try:
        with open(LOG, "a", encoding="utf-8", buffering=1) as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), m))
    except OSError:
        pass


def main():
    log("=== watchdog START pid=%d ===" % os.getpid())
    consecutive_fail = 0
    while True:
        try:
            bad = False
            if not os.path.isdir("T:/"):
                bad = True
                why = "T: not present"
            else:
                # write probe
                p = "T:/_okt_wd.tmp"
                try:
                    with open(p, "wb") as f:
                        f.write(b"x" * 4096)
                    if os.path.getsize(p) != 4096:
                        bad = True
                        why = "write probe size mismatch"
                    os.remove(p)
                except OSError as e:
                    bad = True
                    why = "write probe failed: %s" % e
                if not bad:
                    errs = tmove.mount_log_errors()
                    if errs:
                        bad = True
                        why = "mount.log errors: %s" % errs

            if bad:
                consecutive_fail += 1
                log("UNHEALTHY (%s) fail#%d -> flush dns + restart mount" % (why, consecutive_fail))
                tmove.clean_spool(0)
                tmove.flush_dns()
                time.sleep(5)
                ok = tmove.restart_mount(LOG, wait=60)
                log("restart result ok=%s T free=%d" % (ok, tmove.t_free()))
                if ok:
                    consecutive_fail = 0
                else:
                    # backoff
                    wait = min(300, 60 * consecutive_fail)
                    log("still unhealthy, backoff %ds" % wait)
                    time.sleep(wait)
            else:
                consecutive_fail = 0
        except Exception as e:  # noqa: BLE001
            log("watchdog exception: %s" % e)
        time.sleep(30)


if __name__ == "__main__":
    main()

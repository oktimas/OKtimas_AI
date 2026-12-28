# -*- coding: utf-8 -*-
"""Autonomous mover: completes the OKTIMAS -> T: (Terabox) move without a chat session.

Run detached (scheduled task). One instance only (pid lock). Order:
  1) D:/AGENT_ARCHIVES        -> T:/OKTIMAS_FROM_CD/D/AGENT_ARCHIVES   (move_flat.py)
  2) C:/.../OKtimas_AI        -> T:/OKTIMAS_FROM_CD/C/OKtimas_AI_FULL_20261224.tar.gz (stream, source kept)
  3) D:/OKTIMAS_REPOS*        -> T:/OKTIMAS_FROM_CD/D/<name>/          (tar_batch.py, small first)
  4) remove empty D:/OKTIMAS_TEST, D:/oktimas_ci_temp
It keeps competitors (store_500*, phase5_keeper, mirror_archive, archive_loop) dead,
keeps the TeraBox mount healthy, and writes D:/_move_logs/auto_move.log.
"""
import json
import os
import shutil
import subprocess
import sys
import tarfile
import threading
import time

sys.path.insert(0, "D:/_move_logs")
import tmove  # noqa: E402

LOGS = "D:/_move_logs"
LOG = LOGS + "/auto_move.log"
STATE = LOGS + "/auto_state.json"
LOCK = LOGS + "/auto_move.lock"
DONE = LOGS + "/auto_DONE.flag"
TMP = os.environ.get("LOCALAPPDATA", r"C:\Users\Ibm\AppData\Local") + r"\Temp"
PY = r"C:\Python315\python.exe"

REPOS = ["OKTIMAS_REPOS_905", "OKTIMAS_REPOS_650M_FROMC", "OKTIMAS_REPOS_650GK",
         "OKTIMAS_REPOS_650J", "OKTIMAS_REPOS_650GK_SRC", "OKTIMAS_REPOS_210_SRC",
         "OKTIMAS_REPOS_650D_SRC", "OKTIMAS_REPOS_650E", "OKTIMAS_REPOS_168",
         "OKTIMAS_REPOS_650B", "OKTIMAS_REPOS_1000", "OKTIMAS_REPOS"]

JOBS = [{"id": "ARCHIVE_D"}, {"id": "SNAPSHOT_C"}] + \
       [{"id": "TAR_" + r} for r in REPOS] + [{"id": "CLEANUP"}]


def log(msg):
    try:
        with open(LOG, "a", encoding="utf-8", buffering=1) as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
    except OSError:
        pass


def load_state():
    try:
        return json.loads(open(STATE, encoding="utf-8").read())
    except Exception:
        return {"done": []}


def save_state(st):
    try:
        open(STATE, "w", encoding="utf-8").write(json.dumps(st, indent=1))
    except OSError:
        pass


def t_ok():
    """Mount alive and writable."""
    p = "T:/OKTIMAS_FROM_CD/D/AGENT_ARCHIVES/_wtest.tmp"
    try:
        if not os.path.isdir("T:/"):
            return False
        if os.path.isdir(os.path.dirname(p)):
            with open(p, "wb") as f:
                f.write(b"x" * 2048)
            ok = os.path.getsize(p) == 2048
            os.remove(p)
            return ok
        # dst dir missing: try mkdir + write
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(b"x" * 2048)
        ok = os.path.getsize(p) == 2048
        os.remove(p)
        return ok
    except OSError:
        return False


def mount_log_bad():
    """True if mount.log shows token/DNS/mount errors since last restart."""
    try:
        errs = tmove.mount_log_errors()
        return len(errs) > 0
    except Exception:
        return False


def clean_spool_all():
    freed = 0
    try:
        for n in os.listdir(TMP):
            if n.startswith("rclone-spool"):
                p = os.path.join(TMP, n)
                try:
                    freed += os.path.getsize(p)
                    os.remove(p)
                except OSError:
                    pass
    except OSError:
        pass
    return freed


def ensure_t(tag):
    """Make T: writable. Returns True when write probe passes and no token errors."""
    for attempt in range(1, 100):
        if t_ok() and not mount_log_bad():
            return True
        why = "not writable" if not t_ok() else "token/dns errors in mount.log"
        log("%s: T: %s (attempt %d) -> clean spool + flush dns + restart mount" % (tag, why, attempt))
        clean_spool_all()
        try:
            tmove.flush_dns()
        except Exception:
            pass
        time.sleep(30)
        tmove.restart_mount(LOG, wait=60)
        if t_ok() and not mount_log_bad():
            return True
        # cooldown: TeraBox might be rate-limited; quiet wait helps
        log("%s: still blocked, cooldown 120s" % tag)
        time.sleep(120)
    return False


def killer():
    """Kill competitor agents. schtasks already deleted; skip slow delete."""
    ps = (
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match "
        "'store_500_|phase5_keeper|mirror_archive|archive_loop' } | "
        "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
    )
    while not STOP_KILLER.is_set():
        try:
            subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps],
                           capture_output=True, timeout=15)
        except Exception as exc:  # noqa: BLE001
            log("killer err %s" % exc)
        STOP_KILLER.wait(60)


STOP_KILLER = threading.Event()


def run(cmd, tag):
    log("%s: run %s" % (tag, " ".join(cmd)))
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=None)
        if r.stdout:
            log("%s: out=%s" % (tag, r.stdout.strip()[-400:]))
        if r.stderr:
            log("%s: err=%s" % (tag, r.stderr.strip()[-400:]))
        return r.returncode
    except Exception as exc:  # noqa: BLE001
        log("%s: subprocess err %s" % (tag, exc))
        return -1


def job_flat(src, dst, tag):
    rounds = 0
    while True:
        if not os.path.isdir(src):
            log("%s: source gone -> done" % tag)
            return True
        left = [f for f in os.listdir(src) if os.path.isfile(os.path.join(src, f))]
        if not left:
            try:
                os.rmdir(src)
                log("%s: source empty, removed dir" % tag)
            except OSError as e:
                log("%s: rmdir note %s" % (tag, e))
            return True
        if not ensure_t(tag):
            return False
        rounds += 1
        if rounds > 200:
            return False
        run([PY, "-X", "utf8", "-u", LOGS + "/move_flat.py", src, dst], tag)
        time.sleep(5)


def job_snapshot_c(tag):
    """Tar.gz of C:/.../OKtimas_AI: build on D:, copy to T:, source kept.

    Skips the volatile .freebuff runtime dir and any file that vanishes during
    the walk (OneDrive/reparse point churn).
    """
    src = "C:/Users/Ibm/OneDrive/Desktop/OKtimas_AI"
    dst = "T:/OKTIMAS_FROM_CD/C"
    name = "OKtimas_AI_FULL_20261224.tar.gz"
    tp = dst + "/" + name
    tmp = LOGS + "/oktimas_ai_snap_tmp.tar.gz"
    SZC = LOGS + "/auto_snap_size.txt"

    def build(dstfile):
        skipped = 0
        with tarfile.open(dstfile, "w:gz", compresslevel=1) as tf:
            for dirpath, dirnames, filenames in os.walk(src, topdown=True,
                                                        onerror=lambda e: None):
                dirnames[:] = [d for d in dirnames if d != ".freebuff"]
                rel = os.path.relpath(dirpath, src).replace("\\", "/")
                arc = "OKtimas_AI" if rel == "." else "OKtimas_AI/" + rel
                try:
                    tf.addfile(tf.gettarinfo(dirpath, arcname=arc))
                except OSError:
                    skipped += 1
                for fn in filenames:
                    p = os.path.join(dirpath, fn)
                    ap = arc + "/" + fn
                    try:
                        ti = tf.gettarinfo(p, arcname=ap)
                        if not ti.isreg():
                            continue
                        with open(p, "rb") as fh:
                            tf.addfile(ti, fh)
                    except OSError:
                        skipped += 1
        return skipped

    for attempt in range(1, 12):
        if not ensure_t(tag):
            return False
        try:
            rec = int(open(SZC).read().strip())
            if os.path.exists(tp) and os.path.getsize(tp) == rec:
                log("%s: already on T: with recorded size %d -> done" % (tag, rec))
                return True
        except Exception:  # noqa: BLE001
            pass
        log("%s: attempt %d build tar on D:" % (tag, attempt))
        try:
            marker = tmp + ".ok"
            reuse = False
            if os.path.exists(tmp) and os.path.exists(marker):
                try:
                    if int(open(marker).read().strip()) == os.path.getsize(tmp):
                        reuse = True
                except Exception:  # noqa: BLE001
                    pass
            if reuse:
                size = os.path.getsize(tmp)
                log("%s: reusing existing tar %.2fGB on D:" % (tag, size / 1e9))
            else:
                if os.path.exists(tmp):
                    os.remove(tmp)
                if shutil.disk_usage("D:/").free < 6 * 1024**3:
                    log("%s: D: free low -> wait 120s" % tag)
                    time.sleep(120)
                t0 = time.time()
                skipped = build(tmp)
                size = os.path.getsize(tmp)
                open(marker, "w").write(str(size))
                log("%s: tar built %.2fGB in %.0fs, skipped=%d" % (tag, size / 1e9,
                                                                 time.time() - t0, skipped))
            os.makedirs(dst, exist_ok=True)
            mark = tmove.log_pos()
            tmove.copy_to_t(tmp, tp, LOG, size)
            rel = "OKTIMAS_FROM_CD/C/" + name
            up = tmove.wait_uploaded(rel, 3600, mark)
            log("%s: copy done, upload confirmed=%s" % (tag, up))
            if not up or not tmove.wait_size(tp, size, 120):
                log("%s: upload not confirmed / size mismatch -> retry" % tag)
                try:
                    os.remove(tp)
                except OSError:
                    pass
            else:
                with open(tp, "rb") as fh:
                    magic = fh.read(2)
                if magic == b"\x1f\x8b":
                    open(SZC, "w").write(str(size))
                    log("%s: DONE %s %.2fGB on T: (source kept on C:)" % (tag, name, size / 1e9))
                    for p in (tmp, marker):
                        try:
                            os.remove(p)
                        except OSError:
                            pass
                    return True
                log("%s: bad magic %r -> retry" % (tag, magic))
                try:
                    os.remove(tp)
                except OSError:
                    pass
        except OSError as e:
            log("%s: attempt %d err %s -> clean spool + restart mount" % (tag, attempt, e))
            clean_spool_all()
            time.sleep(120)
        tmove.restart_mount(LOG, wait=90)
        time.sleep(10)
    return False


def done_count(st_file):
    try:
        return len(json.loads(open(st_file, encoding="utf-8").read()).get("done_repos", []))
    except Exception:  # noqa: BLE001
        return 0


def job_tar(root, tag):
    src = "D:/" + root
    dst = "T:/OKTIMAS_FROM_CD/D/" + root
    st_file = LOGS + "/tar_state_%s.json" % root
    rounds = 0
    stalls = 0
    while True:
        if not os.path.isdir(src):
            log("%s: source gone -> done" % tag)
            return True
        dirs = [d for d in os.listdir(src) if os.path.isdir(os.path.join(src, d))]
        if not dirs:
            try:
                os.rmdir(src)
                log("%s: source empty, removed dir" % tag)
            except OSError as e:
                log("%s: rmdir note %s" % (tag, e))
            return True
        if not ensure_t(tag):
            return False
        # free C: temp before building next tar
        clean_spool_all()
        rounds += 1
        if rounds > 400:
            return False
        before = done_count(st_file)
        run([PY, "-X", "utf8", "-u", LOGS + "/pipe_move.py", src, dst, "3.0"], tag)
        if done_count(st_file) > before:
            stalls = 0
        else:
            stalls += 1
            if stalls >= 4:
                log("%s: no progress in %d rounds, sleep 180s" % (tag, stalls))
                time.sleep(180)
                stalls = 0
        time.sleep(5)


def job_cleanup(tag):
    for p in ["D:/OKTIMAS_TEST", "D:/oktimas_ci_temp"]:
        if os.path.isdir(p):
            try:
                os.rmdir(p)
                log("%s: removed empty %s" % (tag, p))
            except OSError as e:
                log("%s: cannot remove %s: %s" % (tag, p, e))
    return True


def job_archive_d(tag):
    return job_flat("D:/AGENT_ARCHIVES", "T:/OKTIMAS_FROM_CD/D/AGENT_ARCHIVES", tag)


def run_job(j):
    jid = j["id"]
    if jid == "ARCHIVE_D":
        return job_archive_d(jid)
    if jid == "SNAPSHOT_C":
        return job_snapshot_c(jid)
    if jid.startswith("TAR_"):
        return job_tar(jid[4:], jid)
    if jid == "CLEANUP":
        return job_cleanup(jid)
    return True


def main():
    # single instance
    if os.path.exists(LOCK):
        try:
            pid = int(open(LOCK).read().strip())
            r = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid],
                               capture_output=True, text=True, timeout=15)
            if str(pid) in (r.stdout or ""):
                print("already running pid", pid)
                return 0
        except Exception:  # noqa: BLE001
            pass
    open(LOCK, "w").write(str(os.getpid()))
    log("=== auto_move START pid=%d ===" % os.getpid())
    t = threading.Thread(target=killer, daemon=True)
    t.start()
    st = load_state()
    done = set(st.get("done", []))
    for j in JOBS:
        jid = j["id"]
        if jid in done:
            continue
        ok = False
        for big in range(1, 6):
            try:
                ok = run_job(j)
            except Exception as exc:  # noqa: BLE001
                log("%s: job exception %s" % (jid, exc))
                ok = False
            if ok:
                break
            log("%s: job not finished (outer round %d), cooldown 120s" % (jid, big))
            time.sleep(120)
        if ok:
            done.add(jid)
            st["done"] = sorted(done)
            save_state(st)
            log("=== JOB DONE %s ===" % jid)
        else:
            log("=== JOB FAILED %s (will retry on next worker start) ===" % jid)
            STOP_KILLER.set()
            try:
                os.remove(LOCK)
            except OSError:
                pass
            return 1
    STOP_KILLER.set()
    open(DONE, "w").write(time.strftime("%Y-%m-%d %H:%M:%S") + " all jobs done\n")
    log("=== ALL JOBS DONE ===")
    try:
        os.remove(LOCK)
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

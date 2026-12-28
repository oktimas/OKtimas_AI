"""Final verification of the OKTIMAS C:/D: -> T: move.

Reads every tar on T: (magic bytes + size) and compares with move state.
Restarts the Terabox mount only when T: is actually down.
Prints "ALL ROOTS OK: True" when every root passes.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import tmove
except Exception:  # noqa: BLE001
    tmove = None

T = "T:/OKTIMAS_FROM_CD"
ROOTS = ["OKTIMAS_REPOS_905", "OKTIMAS_REPOS_650M_FROMC", "OKTIMAS_REPOS_650GK",
         "OKTIMAS_REPOS_650J", "OKTIMAS_REPOS_650GK_SRC", "OKTIMAS_REPOS_210_SRC",
         "OKTIMAS_REPOS_650D_SRC", "OKTIMAS_REPOS_650E", "OKTIMAS_REPOS_168",
         "OKTIMAS_REPOS_650B", "OKTIMAS_REPOS_1000", "OKTIMAS_REPOS"]
LOGS = "D:/_move_logs"
LOG = LOGS + "/verify_t.log"


def state(name):
    p = "%s/tar_state_%s.json" % (LOGS, name)
    try:
        return json.loads(open(p, encoding="utf-8").read())
    except Exception:  # noqa: BLE001
        return None


def out(msg):
    print(msg, flush=True)


def t_ok():
    try:
        os.listdir("T:/")
        return True
    except OSError:
        return False


def ensure_t():
    for _ in range(3):
        if t_ok():
            return True
        if tmove is not None:
            tmove.restart_mount(LOG, wait=60)
        else:
            time.sleep(15)
    return t_ok()


def read_magic(p, tries=5):
    """Read first 6 bytes with retries. Restart mount only if T: is down."""
    last = None
    for _ in range(tries):
        try:
            with open(p, "rb") as f:
                return f.read(6), None
        except OSError as e:
            last = e
            if not t_ok():
                ensure_t()
            time.sleep(3)
    return None, last


def check_root(r):
    d = T + "/D/" + r
    st = state(r)
    files = None
    for _ in range(5):
        try:
            ensure_t()
            files = [n for n in sorted(os.listdir(d)) if n.endswith(".tar")]
            break
        except OSError as e:
            out("  %-26s LIST ERR %s" % (r, e))
            time.sleep(4)
    if files is None:
        return False
    tot = 0
    bad = []
    for n in files:
        p = d + "/" + n
        try:
            sz = os.path.getsize(p)
        except OSError as e:
            out("  %-26s SIZE ERR %s %s" % (r, n, e))
            return False
        mg, err = read_magic(p)
        if err is not None:
            out("  %-26s MAGIC ERR %s %s" % (r, n, err))
            return False
        if mg not in (b"BATCH_", b"OKTIMA"):
            bad.append(n)
        tot += sz
    src_gone = not os.path.isdir("D:/" + r)
    stat = ("state done=%d batches=%d" % (len(st["done_repos"]), len(st["batches"]))) if st else "NO STATE"
    ok = bool(files) and not bad and st is not None and len(st["batches"]) >= len(files) and src_gone
    out("  %-26s %s files=%d tot=%.2fGB badmagic=%d src_gone=%s %s"
        % (r, "OK" if ok else "CHECK", len(files), tot / 1e9, len(bad), src_gone, stat))
    return ok


def main():
    out("time " + time.strftime("%Y-%m-%d %H:%M:%S"))
    for d in "CDT":
        try:
            import shutil
            out("free %s: %.2f GB" % (d, shutil.disk_usage(d + ":/").free / 1e9))
        except OSError:
            pass

    out("\n[1] C: live workspace + snapshot")
    live = "C:/Users/Ibm/OneDrive/Desktop/OKtimas_AI"
    out("  live dir exists: %s" % os.path.isdir(live))
    snap = T + "/C/OKtimas_AI_FULL_20261224.tar.gz"
    try:
        sz = os.path.getsize(snap)
        with open(snap, "rb") as f:
            mg = f.read(2)
        out("  snapshot: %d bytes, gzip magic ok: %s" % (sz, mg == b"\x1f\x8b"))
    except OSError as e:
        out("  snapshot ERR %s" % e)

    out("\n[2] backups")
    try:
        z = [n for n in os.listdir(T + "/OKTIMAS_BACKUPS")]
        out("  T:/OKTIMAS_BACKUPS entries: %d" % len(z))
    except OSError as e:
        out("  note: %s" % e)

    out("\n[3] repo roots on T: vs state")
    allok = True
    for r in ROOTS:
        try:
            ok = check_root(r)
        except OSError as e:
            out("  %-26s ERR %s" % (r, e))
            ok = False
        if not ok:
            allok = False

    out("\nALL ROOTS OK: %s" % allok)
    try:
        out("auto_state: " + open(LOGS + "/auto_state.json", encoding="utf-8").read().replace("\n", " "))
    except OSError as e:
        out("auto_state ERR %s" % e)
    out("DONE flag: %s" % os.path.exists(LOGS + "/auto_DONE.flag"))


main()

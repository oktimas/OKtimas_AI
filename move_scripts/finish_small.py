"""Move the last small OKTIMAS leftovers to T:, then remove empty leftover dirs."""
import io
import os
import stat
import sys
import tarfile
import time

sys.path.insert(0, "D:/_move_logs")
import tmove  # noqa: E402

LOG = "D:/_move_logs/finish_small.log"
TMP = "D:/_move_logs/okt_tar/small_leftovers.tar"
DST = "T:/OKTIMAS_FROM_CD/D/small_leftovers_20261227.tar"
ITEMS = ["D:/_cloudstage_2026-12-16", "D:/oktimas_workspace"]
EMPTY_DIRS = ["D:/OKTIMAS_TEST", "D:/oktimas_ci_temp", "D:/_cloudstage_2026-12-15",
              "D:/OKTIMAS_GALAXY", "D:/oktimas_workspace",
              "C:/Users/Ibm/.oktimas", "C:/Users/Ibm/OKTIMAS"]


def log(m):
    tmove.log(LOG, m)


def main():
    log("=== finish_small START ===")
    items = [p for p in ITEMS if os.path.exists(p)]
    if items:
        with tarfile.open(TMP, "w") as tf:
            for base in items:
                name = os.path.basename(base)
                tf.add(base, arcname=name)
        size = os.path.getsize(TMP)
        log("tar built %.2fMB" % (size / 1e6))
        mark = tmove.log_pos()
        tmove.copy_to_t(TMP, DST, LOG, size)
        rel = "OKTIMAS_FROM_CD/D/small_leftovers_20261227.tar"
        up = tmove.wait_uploaded(rel, 3600, mark)
        ok = up and tmove.wait_size(DST, size, 120)
        log("upload confirmed=%s size_ok=%s" % (up, ok))
        if not ok:
            log("ABORT: upload not verified, sources kept")
            return 1
        import shutil

        def rmtree_force(p):
            bs = chr(92)
            pref = bs + bs + "?" + bs
            pp = pref + os.path.abspath(p).replace("/", bs)

            def onexc(func, path, exc):
                try:
                    os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
                    func(path)
                except OSError:
                    pass
            shutil.rmtree(pp, onexc=onexc)
            return not os.path.exists(pp)

        for base in items:
            if rmtree_force(base):
                log("removed %s" % base)
            else:
                log("rmtree incomplete %s" % base)
        try:
            os.remove(TMP)
        except OSError:
            pass
    for p in EMPTY_DIRS:
        if os.path.isdir(p):
            try:
                os.rmdir(p)
                log("removed empty %s" % p)
            except OSError as e:
                log("note %s: %s" % (p, e))
    log("=== finish_small DONE ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Tar-batch mover for big repo trees: D:/OKTIMAS_REPOS* -> T: tar.gz batches.

Usage: tar_batch.py SRC_ROOT DST_ROOT [budget_gb]
Each batch packs repo dirs (uncompressed budget ~2 GB) into one tar.gz
(compresslevel=1) with a BATCH_MANIFEST.txt inside, uploads it to DST,
size-verifies it, then deletes the source repo dirs and records state.
Resume-safe: repos already recorded in state are skipped.
"""
import json, os, shutil, stat, sys, tarfile, time, io
sys.path.insert(0, "D:/_move_logs")
from tmove import *

SRC = sys.argv[1].rstrip("/\\")
DST = sys.argv[2].rstrip("/\\")
BUDGET = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0  # GB uncompressed per batch
name = os.path.basename(SRC)
LOG = "D:/_move_logs/tar_%s.log" % name
STATE = "D:/_move_logs/tar_state_%s.json" % name
TMPDIR = "D:/_move_logs/okt_tar"
os.makedirs(TMPDIR, exist_ok=True)


def dfree():
    return shutil.disk_usage("D:/").free


def rmtree_force(p):
    """Delete a tree, long-path safe. Returns True when gone."""
    bs = chr(92)
    pref = bs + bs + "?" + bs
    sp = str(p)
    if not sp.startswith(pref):
        p = pref + os.path.abspath(sp).replace("/", bs)

    def onexc(func, path, exc):
        try:
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
            func(path)
        except OSError:
            pass

    for _ in range(3):
        try:
            shutil.rmtree(p, onexc=onexc)
        except TypeError:
            try:
                shutil.rmtree(p, onerror=lambda f, pa, ex: onexc(f, pa, ex))
            except OSError:
                pass
        except OSError:
            pass
        if not os.path.exists(p):
            return True
    return not os.path.exists(p)


def load_state():
    try:
        return json.loads(open(STATE, encoding="utf-8").read())
    except Exception:
        return {"done_repos": [], "batches": []}


def save_state(st):
    open(STATE, "w", encoding="utf-8").write(json.dumps(st, indent=0))


def dir_files_bytes(p):
    n = 0
    b = 0
    for r, ds, fs in os.walk(p):
        for f in fs:
            try:
                b += os.path.getsize(os.path.join(r, f))
                n += 1
            except OSError:
                pass
    return n, b


def build_tar(repos, out):
    """Build an uncompressed tar of the given repos.

    Walks each repo manually with the \\?\\ long-path prefix so that files
    whose full path exceeds MAX_PATH (260 chars) are still readable on
    Windows. Individual files that cannot be stat'd or read are skipped
    instead of aborting the whole batch.
    """
    import stat as _stat
    with tarfile.open(out, "w:") as tf:
        man = "OKTIMAS tar batch\nfolder: %s\nrepos: %d\ncreated: %s\n\n" % (name, len(repos), time.strftime("%Y-%m-%d %H:%M:%S"))
        man += "\n".join(repos) + "\n"
        bi = tarfile.TarInfo("BATCH_MANIFEST.txt")
        data = man.encode("utf-8")
        bi.size = len(data)
        bi.mtime = int(time.time())
        tf.addfile(bi, io.BytesIO(data))
        for rp in repos:
            src_repo = os.path.join(SRC, rp)
            pref_repo = "\\\\?\\" + os.path.abspath(src_repo)
            try:
                st = os.stat(pref_repo)
            except OSError as e:
                log(LOG, "skip repo %s: %s" % (rp, e))
                continue
            ti = tarfile.TarInfo(rp + "/")
            ti.type = tarfile.DIRTYPE
            ti.mode = _stat.S_IMODE(st.st_mode)
            ti.mtime = int(st.st_mtime)
            tf.addfile(ti)
            for dirpath, dirnames, filenames in os.walk(pref_repo):
                dirnames.sort()
                filenames.sort()
                rel = dirpath[len(pref_repo):].replace("\\", "/").lstrip("/")
                if rel:
                    arc_dir = rp + "/" + rel
                    try:
                        dst = os.stat(dirpath)
                        tdir = tarfile.TarInfo(arc_dir + "/")
                        tdir.type = tarfile.DIRTYPE
                        tdir.mode = _stat.S_IMODE(dst.st_mode)
                        tdir.mtime = int(dst.st_mtime)
                        tf.addfile(tdir)
                    except OSError as e:
                        log(LOG, "skip dir %s: %s" % (arc_dir, e))
                for fn in filenames:
                    full_pref = os.path.join(dirpath, fn)
                    arc = (rp + "/" + rel + "/" + fn) if rel else (rp + "/" + fn)
                    arc = arc.replace("//", "/")
                    try:
                        fst = os.stat(full_pref)
                    except OSError as e:
                        log(LOG, "skip stat %s: %s" % (arc, e))
                        continue
                    if not _stat.S_ISREG(fst.st_mode):
                        continue
                    ti = tarfile.TarInfo(arc)
                    ti.size = fst.st_size
                    ti.mtime = int(fst.st_mtime)
                    ti.mode = _stat.S_IMODE(fst.st_mode)
                    ti.type = tarfile.REGTYPE
                    try:
                        with open(full_pref, "rb") as fh:
                            tf.addfile(ti, fh)
                    except OSError as e:
                        log(LOG, "skip file %s: %s" % (arc, e))


def upload(tp, size):
    """Upload with up to 3 attempts. Returns True if size verified on T:."""
    for attempt in range(1, 4):
        try:
            if dfree() < size + 1024 ** 3:
                f = clean_spool()
                log(LOG, "spool clean %.0fMB D free=%.2fGB" % (f / 1e6, dfree() / 1e9))
                if dfree() < size + 400 * 1024 ** 2:
                    log(LOG, "D: low, wait 90s")
                    time.sleep(90)
            t0 = time.time()
            mark = log_pos()
            copy_to_t(TMP, tp, LOG, size)
            rel = tp.replace("\\", "/")
            if rel.upper().startswith("T:/"):
                rel = rel[3:]
            up = wait_uploaded(rel, 5400, mark)
            if not up:
                log(LOG, "attempt %d UPLOAD-NOT-CONFIRMED in %ds" % (attempt, time.time() - t0))
                continue
            if not wait_size(tp, size, 180):
                log(LOG, "attempt %d SIZE-TIMEOUT" % attempt)
                continue
            log(LOG, "upload confirmed in %.0fs" % (time.time() - t0))
            return True
        except OSError as e:
            log(LOG, "attempt %d ERR %s -> restart mount" % (attempt, e))
            time.sleep(120)
            restart_mount(LOG, wait=90)
    return False


def main():
    log(LOG, "=== tar_batch START %s -> %s budget=%.1fGB ===" % (SRC, DST, BUDGET))
    try:
        os.makedirs(DST, exist_ok=True)
    except OSError as e:
        log(LOG, "DST mkdir err %s" % e)
    st = load_state()
    done = set(st["done_repos"])
    repos = [d for d in sorted(os.listdir(SRC)) if os.path.isdir(os.path.join(SRC, d))]
    leftover = [r for r in repos if r in done]
    for r in leftover:
        rmtree_force(os.path.join(SRC, r))
        if os.path.exists(os.path.join(SRC, r)):
            log(LOG, "leftover still present: %s" % r)
    if leftover:
        log(LOG, "cleaned %d leftover done repos" % len(leftover))
    repos = [d for d in sorted(os.listdir(SRC)) if os.path.isdir(os.path.join(SRC, d))]
    todo = [r for r in repos if r not in done]
    log(LOG, "repos total=%d done=%d todo=%d" % (len(repos), len(done), len(todo)))

    bi = len(st["batches"]) + 1
    idx = 0
    while idx < len(todo):
        batch = []
        bbytes = 0
        while idx < len(todo):
            r = todo[idx]
            p = os.path.join(SRC, r)
            n, b = dir_files_bytes(p)
            if b > 8.5e9:
                log(LOG, "SKIP huge repo %s (%.2fGB) - handle separately" % (r, b / 1e9))
                idx += 1
                continue
            if batch and bbytes + b > BUDGET * 1e9:
                break
            batch.append((r, n, b))
            bbytes += b
            idx += 1
            if len(batch) >= 200:
                break
        if not batch:
            continue
        rnames = [x[0] for x in batch]
        bname = "batch_%s_%03d.tar" % (time.strftime("%Y%m%d_%H%M"), bi)
        TMP = os.path.join(TMPDIR, "cur.tar.gz")
        # need TMP global for upload()
        globals()["TMP"] = TMP
        tp = DST + "/" + bname
        log(LOG, "BATCH %s repos=%d src=%.2fGB" % (bname, len(rnames), bbytes / 1e9))
        t0 = time.time()
        try:
            build_tar(rnames, TMP)
        except Exception as e:
            log(LOG, "tar build ERR %s: %s (batch skipped)" % (bname, e))
            try:
                os.remove(TMP)
            except OSError:
                pass
            continue
        size = os.path.getsize(TMP)
        log(LOG, "  tar built %.2fGB in %.0fs" % (size / 1e9, time.time() - t0))
        ok = upload(tp, size)
        if ok:
            st["batches"].append({"file": bname, "repos": rnames, "bytes": size, "at": time.strftime("%Y-%m-%d %H:%M:%S")})
            for r in rnames:
                rmtree_force(os.path.join(SRC, r))
                if os.path.exists(os.path.join(SRC, r)):
                    log(LOG, "  rmtree fail %s (will retry next run)" % r)
            st["done_repos"].extend(rnames)
            save_state(st)
            bi += 1
            log(LOG, "DONE %s uploaded+verified, %d repos source deleted" % (bname, len(rnames)))
        else:
            log(LOG, "FAIL batch %s (kept %d repos on source)" % (bname, len(rnames)))
            bi += 1
        try:
            os.remove(TMP)
        except OSError:
            pass
        # refresh state
        done = set(st["done_repos"])
    log(LOG, "=== tar_batch END %s done_repos=%d ===" % (name, len(st["done_repos"])))


if __name__ == "__main__":
    main()

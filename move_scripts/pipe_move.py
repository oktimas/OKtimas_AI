"""Pipelined tar-batch mover: build the next batch while the last one uploads.

Same contract as tar_batch.py: SRC_ROOT DST_ROOT [budget_gb], same state file,
same log, same safety rule (source is deleted ONLY after the mount log shows
upload succeeded AND the T: file size matches). Difference: up to MAX_PENDING
batches may be in flight, so tar building overlaps TeraBox upload.
"""
import io
import json
import os
import stat
import shutil
import sys
import tarfile
import time

sys.path.insert(0, "D:/_move_logs")
import tmove  # noqa: E402

SRC = sys.argv[1].rstrip("/\\")
DST = sys.argv[2].rstrip("/\\")
BUDGET = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
name = os.path.basename(SRC)
LOG = "D:/_move_logs/tar_%s.log" % name
STATE = "D:/_move_logs/tar_state_%s.json" % name
TMPDIR = "D:/_move_logs/okt_tar"
MAX_PENDING = 2
MIN_DFREE = 12 * 1024 ** 3
PENDING_TIMEOUT = 7200
os.makedirs(TMPDIR, exist_ok=True)


def log(msg):
    tmove.log(LOG, msg)


def dfree():
    return shutil.disk_usage("D:/").free


def _pref(p):
    bs = chr(92)
    pre = bs + bs + "?" + bs
    sp = str(p)
    if sp.startswith(pre):
        return sp
    return pre + os.path.abspath(sp).replace("/", bs)


def rmtree_force(p):
    pp = _pref(p)

    def onexc(func, path, exc):
        try:
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
            func(path)
        except OSError:
            pass

    for _ in range(3):
        try:
            shutil.rmtree(pp, onexc=onexc)
        except TypeError:
            try:
                shutil.rmtree(pp, onerror=lambda f, pa, ex: onexc(f, pa, ex))
            except OSError:
                pass
        except OSError:
            pass
        if not os.path.exists(pp):
            return True
    return not os.path.exists(pp)


def load_state():
    try:
        st = json.loads(open(STATE, encoding="utf-8").read())
    except Exception:  # noqa: BLE001
        st = {}
    st.setdefault("done_repos", [])
    st.setdefault("batches", [])
    st.setdefault("pending", [])
    return st


def save_state(st):
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(json.dumps(st, indent=0))
    os.replace(tmp, STATE)


def dir_files_bytes(p):
    n = 0
    b = 0
    for r, ds, fs in os.walk(p, onerror=lambda e: None):
        for f in fs:
            try:
                b += os.path.getsize(os.path.join(r, f))
                n += 1
            except OSError:
                pass
    return n, b


def build_tar(repos, out):
    bs = chr(92)
    pre = bs + bs + "?" + bs
    with tarfile.open(out, "w:") as tf:
        man = ("OKTIMAS tar batch\nfolder: %s\nrepos: %d\ncreated: %s\n\n"
               % (name, len(repos), time.strftime("%Y-%m-%d %H:%M:%S")))
        man += "\n".join(repos) + "\n"
        bi = tarfile.TarInfo("BATCH_MANIFEST.txt")
        data = man.encode("utf-8")
        bi.size = len(data)
        bi.mtime = int(time.time())
        tf.addfile(bi, io.BytesIO(data))
        for rp in repos:
            src_repo = os.path.join(SRC, rp)
            pref_repo = _pref(src_repo)
            try:
                st = os.stat(pref_repo)
            except OSError as e:
                log("skip repo %s: %s" % (rp, e))
                continue
            ti = tarfile.TarInfo(rp + "/")
            ti.type = tarfile.DIRTYPE
            ti.mode = stat.S_IMODE(st.st_mode)
            ti.mtime = int(st.st_mtime)
            tf.addfile(ti)
            for dirpath, dirnames, filenames in os.walk(pref_repo):
                dirnames.sort()
                filenames.sort()
                rel = dirpath[len(pref_repo):].replace(bs, "/").lstrip("/")
                if rel:
                    arc_dir = rp + "/" + rel
                    try:
                        dst = os.stat(dirpath)
                        tdir = tarfile.TarInfo(arc_dir + "/")
                        tdir.type = tarfile.DIRTYPE
                        tdir.mode = stat.S_IMODE(dst.st_mode)
                        tdir.mtime = int(dst.st_mtime)
                        tf.addfile(tdir)
                    except OSError as e:
                        log("skip dir %s: %s" % (arc_dir, e))
                for fn in filenames:
                    full = os.path.join(dirpath, fn)
                    arc = (rp + "/" + rel + "/" + fn) if rel else (rp + "/" + fn)
                    arc = arc.replace("//", "/")
                    try:
                        fst = os.stat(full)
                    except OSError as e:
                        log("skip stat %s: %s" % (arc, e))
                        continue
                    if not stat.S_ISREG(fst.st_mode):
                        continue
                    fti = tarfile.TarInfo(arc)
                    fti.size = fst.st_size
                    fti.mtime = int(fst.st_mtime)
                    fti.mode = stat.S_IMODE(fst.st_mode)
                    fti.type = tarfile.REGTYPE
                    try:
                        with open(full, "rb") as fh:
                            tf.addfile(fti, fh)
                    except OSError as e:
                        log("skip file %s: %s" % (arc, e))


def upload_confirmed(pd):
    key = (pd["rel"] + ": vfs cache: upload succeeded").encode("utf-8")
    try:
        with open(tmove.MOUNTLOG, "rb") as f:
            f.seek(max(0, f.seek(0, 2) - 64 * 1024 * 1024))
            data = f.read()
    except OSError:
        return False
    if key not in data:
        return False
    tp = DST + "/" + pd["file"]
    try:
        return os.path.getsize(tp) == pd["bytes"]
    except OSError:
        return False


def t_writable():
    p = DST + "/_wtest.tmp"
    try:
        os.makedirs(DST, exist_ok=True)
        with open(p, "wb") as f:
            f.write(b"x" * 2048)
        ok = os.path.getsize(p) == 2048
        os.remove(p)
        return ok
    except OSError:
        return False


def next_batch(todo):
    batch = []
    bbytes = 0
    for r in todo:
        p = os.path.join(SRC, r)
        n, b = dir_files_bytes(p)
        if b > 8.5e9:
            log("SKIP huge repo %s (%.2fGB) - handle separately" % (r, b / 1e9))
            continue
        if batch and bbytes + b > BUDGET * 1e9:
            break
        batch.append(r)
        bbytes += b
        if len(batch) >= 200:
            break
    return batch, bbytes


def main():
    st = load_state()
    done = set(st["done_repos"])
    pending = st["pending"]
    log("=== pipe START %s -> %s budget=%.1fGB pending=%d done=%d ==="
        % (SRC, DST, BUDGET, len(pending), len(done)))
    try:
        os.makedirs(DST, exist_ok=True)
    except OSError as e:
        log("DST mkdir err %s" % e)
    no_progress = 0
    last_chk = 0.0
    while True:
        changed = False

        # 1) confirm in-flight uploads, then free their source repos
        keep = []
        for pd in pending:
            tp = DST + "/" + pd["file"]
            if upload_confirmed(pd):
                log("upload confirmed: %s (%.2fGB)" % (pd["file"], pd["bytes"] / 1e9))
                freed = 0
                for r in pd["repos"]:
                    if rmtree_force(os.path.join(SRC, r)):
                        freed += 1
                    else:
                        log("  rmtree fail %s" % r)
                st["batches"].append({"file": pd["file"], "repos": pd["repos"],
                                      "bytes": pd["bytes"], "at": time.strftime("%Y-%m-%d %H:%M:%S")})
                st["done_repos"].extend(pd["repos"])
                done.update(pd["repos"])
                log("DONE %s uploaded+verified, %d/%d source repos deleted"
                    % (pd["file"], freed, len(pd["repos"])))
                changed = True
                continue
            if time.time() - pd.get("at_ts", time.time()) > PENDING_TIMEOUT:
                log("TIMEOUT upload not confirmed: %s -> drop, will rebuild" % pd["file"])
                try:
                    os.remove(tp)
                except OSError:
                    pass
                changed = True
                continue
            keep.append(pd)
        if changed:
            pending = keep
            st["pending"] = pending
            save_state(st)

        # 2) source listing
        if not os.path.isdir(SRC):
            if not pending:
                log("source gone, nothing pending -> exit")
                break
            time.sleep(10)
            continue
        dirs = [d for d in sorted(os.listdir(SRC)) if os.path.isdir(os.path.join(SRC, d))]
        left_done = [r for r in dirs if r in done]
        for r in left_done:
            rmtree_force(os.path.join(SRC, r))
        if left_done:
            dirs = [d for d in sorted(os.listdir(SRC)) if os.path.isdir(os.path.join(SRC, d))]
        inflight = set()
        for pd in pending:
            inflight.update(pd["repos"])
        todo = [r for r in dirs if r not in done and r not in inflight]

        if not dirs and not pending:
            try:
                os.rmdir(SRC)
                log("source empty, removed dir")
            except OSError as e:
                log("rmdir note %s" % e)
            break
        if not todo and not pending:
            log("nothing todo, dirs left=%d -> retry delete" % len(dirs))
            no_progress += 1
            if no_progress >= 3:
                log("STUCK: %s" % dirs[:5])
                break
            time.sleep(30)
            continue

        # 3) build + stage next batch when a slot is free
        if todo and len(pending) < MAX_PENDING:
            if dfree() < MIN_DFREE:
                log("D: free %.2fGB low -> wait 120s" % (dfree() / 1e9))
                time.sleep(120)
                continue
            if not t_writable():
                log("T: not writable -> restart mount")
                tmove.restart_mount(LOG, wait=90)
                time.sleep(15)
                continue
            batch, bbytes = next_batch(todo)
            if not batch:
                log("no buildable repos in todo")
                time.sleep(60)
                continue
            bi = len(st["batches"]) + len(pending) + 1
            bname = "batch_%s_%03d.tar" % (time.strftime("%Y%m%d_%H%M"), bi)
            tmp = os.path.join(TMPDIR, "pipe_%s" % bname)
            tp = DST + "/" + bname
            log("BATCH %s repos=%d src=%.2fGB (building)" % (bname, len(batch), bbytes / 1e9))
            t0 = time.time()
            try:
                build_tar(batch, tmp)
            except Exception as e:  # noqa: BLE001
                log("tar build ERR %s: %s (batch skipped)" % (bname, e))
                try:
                    os.remove(tmp)
                except OSError:
                    pass
                no_progress += 1
                if no_progress >= 3:
                    break
                continue
            size = os.path.getsize(tmp)
            log("  tar built %.2fGB in %.0fs" % (size / 1e9, time.time() - t0))
            try:
                t0 = time.time()
                tmove.copy_to_t(tmp, tp, LOG, size)
                log("  staged on T: in %.0fs (%.2fMB/s), upload continues in background"
                    % (time.time() - t0, size / 1e6 / max(1.0, time.time() - t0)))
            except OSError as e:
                log("  stage ERR %s -> drop batch, restart mount" % e)
                try:
                    os.remove(tp)
                except OSError:
                    pass
                try:
                    os.remove(tmp)
                except OSError:
                    pass
                tmove.restart_mount(LOG, wait=90)
                time.sleep(15)
                continue
            try:
                os.remove(tmp)
            except OSError:
                pass
            rel = tp.replace("\\", "/")
            if rel.upper().startswith("T:/"):
                rel = rel[3:]
            pending.append({"file": bname, "repos": batch, "bytes": size,
                            "rel": rel, "at_ts": time.time()})
            st["pending"] = pending
            save_state(st)
            no_progress = 0
            continue

        if time.time() - last_chk > 180:
            last_chk = time.time()
            if not t_writable():
                log("T: not writable while waiting -> restart mount")
                tmove.restart_mount(LOG, wait=90)
                time.sleep(15)
                continue
        time.sleep(10)

    save_state(st)
    log("=== pipe END %s done_repos=%d pending=%d ==="
        % (name, len(st["done_repos"]), len(pending)))


if __name__ == "__main__":
    main()

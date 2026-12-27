import os, sys, tarfile, io, stat, time
sys.path.insert(0, "D:/_move_logs")
import tmove
SRC = "D:/OKTIMAS_REPOS_650D_SRC"
LOG = "D:/_move_logs/test_build.log"
name = "OKTIMAS_REPOS_650D_SRC"
TMPDIR = "D:/_move_logs/okt_tar"
os.makedirs(TMPDIR, exist_ok=True)
out = "D:/_move_logs/okt_tar/test_build.tar"

def log(msg):
    tmove.log(LOG, msg)

repos = ["hacs__integration", "margelo__nitro"]

def build_tar(repos, out):
    with tarfile.open(out, "w:") as tf:
        man = "test\n"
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
                log("skip repo %s: %s" % (rp, e)); continue
            ti = tarfile.TarInfo(rp + "/")
            ti.type = tarfile.DIRTYPE
            ti.mode = stat.S_IMODE(st.st_mode)
            ti.mtime = int(st.st_mtime)
            tf.addfile(ti)
            for dirpath, dirnames, filenames in os.walk(pref_repo):
                dirnames.sort(); filenames.sort()
                rel = dirpath[len(pref_repo):].replace("\\", "/").lstrip("/")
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
                    full_pref = os.path.join(dirpath, fn)
                    arc = (rp + "/" + rel + "/" + fn) if rel else (rp + "/" + fn)
                    arc = arc.replace("//", "/")
                    try:
                        fst = os.stat(full_pref)
                    except OSError as e:
                        log("skip stat %s: %s" % (arc, e)); continue
                    if not stat.S_ISREG(fst.st_mode):
                        continue
                    ti = tarfile.TarInfo(arc)
                    ti.size = fst.st_size
                    ti.mtime = int(fst.st_mtime)
                    ti.mode = stat.S_IMODE(fst.st_mode)
                    ti.type = tarfile.REGTYPE
                    try:
                        with open(full_pref, "rb") as fh:
                            tf.addfile(ti, fh)
                    except OSError as e:
                        log("skip file %s: %s" % (arc, e))

try:
    t0 = time.time()
    build_tar(repos, out)
    print("BUILD OK in %.0fs, size %.2fGB" % (time.time()-t0, os.path.getsize(out)/1e9))
except Exception as e:
    import traceback; traceback.print_exc()
    print("BUILD FAILED:", repr(e))
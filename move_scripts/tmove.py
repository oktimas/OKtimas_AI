"""Shared helpers: copy files to T: (Terabox mount) with verification."""
import hashlib, os, shutil, subprocess, time

TEMP = os.environ.get("LOCALAPPDATA", r"C:\Users\Ibm\AppData\Local") + r"\Temp"
MOUNTLOG = os.path.join(os.environ.get("APPDATA", r"C:\Users\Ibm\AppData\Roaming"),
                        "dev.teraboxdrive.app", "data", "mount.log")
APP = r"C:\Program Files\TeraBox Drive\terabox-drive.exe"
CHUNK = 1024 * 1024


def log(logfile, msg):
    with open(logfile, "a", encoding="utf-8", buffering=1) as f:
        f.write("%s %s\n" % (time.strftime("%H:%M:%S"), msg))


def sha_file(p, size=None):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(CHUNK * 4)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def sha_head_tail(p, size, n=CHUNK):
    """Hash of first n bytes + last n bytes (cheap verify for big files)."""
    h1 = hashlib.sha256()
    h2 = hashlib.sha256()
    with open(p, "rb") as f:
        h1.update(f.read(n))
        if size > n:
            f.seek(max(size - n, 0))
            h2.update(f.read(n))
    return h1.hexdigest() + ":" + h2.hexdigest()


def t_free():
    try:
        return shutil.disk_usage("T:/").free
    except OSError:
        return 0


def c_free():
    return shutil.disk_usage("C:/").free


def clean_spool(min_age=300):
    """Delete stale rclone upload spool files (only call when no upload is active)."""
    freed = 0
    try:
        names = os.listdir(TEMP)
    except OSError:
        return 0
    now = time.time()
    for n in names:
        if not n.startswith("rclone-spool"):
            continue
        p = os.path.join(TEMP, n)
        try:
            if now - os.path.getmtime(p) > min_age:
                sz = os.path.getsize(p)
                os.remove(p)
                freed += sz
        except OSError:
            pass
    return freed


def flush_dns():
    """Flush Windows DNS cache to recover from transient 'no such host' errors."""
    try:
        subprocess.run(["ipconfig", "/flushdns"], capture_output=True, timeout=15)
    except Exception:
        pass


def mount_log_errors(since=None):
    """Return list of recent error markers in mount.log (jsToken/DNS/mount)."""
    errs = []
    try:
        if since is None:
            # only recent tail: avoid stale historical errors
            since = max(0, os.path.getsize(MOUNTLOG) - 4000)
        sz = os.path.getsize(MOUNTLOG)
        if sz < since:
            since = 0
        with open(MOUNTLOG, "rb") as f:
            f.seek(since)
            data = f.read().decode("utf-8", "replace")
        low = data.lower()
        # only critical errors that warrant a mount restart; rclone retries
        # transient upload errors (context canceled / chunks upload error) itself
        for key in ("jsToken not found", "no such host",
                    "did not confirm the mount", "mount retries slowed"):
            if key in low:
                errs.append(key)
    except OSError:
        pass
    return errs


def restart_mount(logfile, wait=45):
    log(logfile, "RESTART mount")
    flush_dns()
    for img in ("terabox-drive.exe", "tbx-core.exe", "rclone.exe"):
        subprocess.run(["taskkill", "/IM", img, "/F"], capture_output=True)
    time.sleep(4)
    subprocess.Popen([APP], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     creationflags=0x00000008)
    # wait for mount with retries
    for i in range(6):
        time.sleep(wait // 6 if wait >= 30 else 5)
        if t_free() > 0:
            break
    # extra settle time
    time.sleep(5)
    ok = t_free() > 0
    if ok:
        log(logfile, "RESTART mount done, T free=%d" % t_free())
    else:
        log(logfile, "RESTART mount still down, T free=%d" % t_free())
    flush_dns()
    return ok


def log_pos():
    try:
        return os.path.getsize(MOUNTLOG)
    except OSError:
        return 0


def wait_uploaded(relpath, timeout=3600, since=None, step=4):
    """Wait until rclone mount log shows the upload of relpath (T:/ relative,
    '/' separated) succeeded. Returns False on timeout."""
    if since is None:
        since = log_pos()
    key = (relpath + ": vfs cache: upload succeeded").encode("utf-8")
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            sz = os.path.getsize(MOUNTLOG)
            if sz < since:
                since = 0
            with open(MOUNTLOG, "rb") as f:
                f.seek(since)
                data = f.read()
                since = f.tell()
        except OSError:
            data = b""
        if key in data:
            return True
        time.sleep(step)
    return False


def wait_size(tp, size, timeout=600, step=2):
    """Poll T: file size until it equals size. Returns True if matched."""
    t0 = time.time()
    last = None
    while time.time() - t0 < timeout:
        try:
            s = os.path.getsize(tp)
            last = s
            if s == size:
                return True
        except OSError:
            pass
        time.sleep(step)
    return False


def copy_to_t(sp, tp, logfile, size=None):
    """Stream source file to T: target. Returns elapsed seconds. Raises on IO error."""
    if size is None:
        size = os.path.getsize(sp)
    t0 = time.time()
    with open(sp, "rb") as fi, open(tp, "wb") as fo:
        while True:
            b = fi.read(CHUNK * 4)
            if not b:
                break
            fo.write(b)
        fo.flush()
    return time.time() - t0

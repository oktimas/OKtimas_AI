# -*- coding: utf-8 -*-
"""ag-grid (CAD690 last item) -> T: via CHUNKED upload (2026-12-24).

Kyun: TeraBox rclone mount is waqt har 1-2 min mein restart hota hai
(spawn ENOMEM / memory pressure) — 1GB single-file upload hamesha marta hai.
Chhote parts (~128MB) stabil window mein nikal jate hain.

Flow:
  1. local clone (agar nahi hai)  -> TEMP/okt_clone_tmp/ag-grid__ag-grid
  2. tar.gz                       -> TEMP/okt_clone_tmp/ag-grid__ag-grid.tar.gz
  3. split into parts (128MiB)    -> TEMP/okt_clone_tmp/ag_grid_parts/
  4. upload each part to T:/OKTIMAS_REPOS/ag-grid__ag-grid.tar.gz.partNN
     (copy + poll exact size up to 300s; T missing par wait; retry)
  5. all parts done -> manifest T:/OKTIMAS_REPOS/ag-grid__ag-grid.tar.gz.parts.json
     (total_bytes, sha256, part count) — reassembly: sort partNN, concat.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(HERE, "docs", "repo_queue_parts",
                   "ag_grid_chunk_upload_2026-12-24.txt")
URL = "https://github.com/ag-grid/ag-grid"
SLUG = "ag-grid__ag-grid"
GIT = r"C:\Program Files\Git\cmd\git.exe"
TAR = r"C:\Windows\System32\tar.exe"
T_ROOT = "T:/OKTIMAS_REPOS"
TMP_ROOT = os.path.join(tempfile.gettempdir(), "okt_clone_tmp")
LOCAL = os.path.join(TMP_ROOT, SLUG)
LOCAL_TAR = os.path.join(TMP_ROOT, SLUG + ".tar.gz")
PARTS_DIR = os.path.join(TMP_ROOT, "ag_grid_parts")
CHUNK = 128 * 1024 * 1024
ENV_FIX = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
           "GCM_INTERACTIVE": "never"}


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def t_alive():
    try:
        return os.path.isdir(T_ROOT)
    except OSError:
        return False


def wait_t(secs=90):
    t0 = time.time()
    while time.time() - t0 < secs:
        if t_alive():
            return True
        time.sleep(3)
    return t_alive()


def ensure_clone():
    if os.path.isdir(os.path.join(LOCAL, ".git")) and \
            os.path.isfile(os.path.join(LOCAL, ".git", "HEAD")) and \
            os.path.isfile(os.path.join(LOCAL, ".git", "index")):
        log("clone already present: %s" % LOCAL)
        return True
    if os.path.isdir(LOCAL):
        shutil.rmtree(LOCAL, ignore_errors=True)
    env = dict(os.environ)
    env.update(ENV_FIX)
    log("cloning %s -> %s" % (URL, LOCAL))
    t0 = time.time()
    r = subprocess.run([GIT, "clone", "--depth", "1", "--single-branch",
                        URL, LOCAL], capture_output=True, text=True,
                       timeout=1800, env=env)
    if r.returncode != 0:
        log("clone FAIL rc=%d %s" % (r.returncode,
                                     (r.stderr or "")[-200:]))
        return False
    log("clone OK %.0fs files=%d" % (time.time() - t0,
          sum(1 for _, _, fs in os.walk(LOCAL) for _ in fs)))
    return True


def ensure_tar():
    if os.path.isfile(LOCAL_TAR) and os.path.getsize(LOCAL_TAR) > 1000:
        log("tar present %.1fMB" % (os.path.getsize(LOCAL_TAR) / 2**20))
        return True
    log("creating tar.gz ...")
    t0 = time.time()
    r = subprocess.run([TAR, "-czf", LOCAL_TAR, "-C", LOCAL, "."],
                       capture_output=True, text=True, timeout=3600)
    if r.returncode != 0 or not os.path.isfile(LOCAL_TAR):
        log("tar FAIL %s" % (r.stderr or "")[-200:])
        return False
    log("tar OK %.1fMB %.0fs" % (os.path.getsize(LOCAL_TAR) / 2**20,
                                 time.time() - t0))
    return True


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(4 * 1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def split_parts():
    os.makedirs(PARTS_DIR, exist_ok=True)
    parts = []
    with open(LOCAL_TAR, "rb") as src:
        i = 0
        while True:
            chunk = src.read(CHUNK)
            if not chunk:
                break
            p = os.path.join(PARTS_DIR, "%s.part%02d" % (SLUG, i))
            with open(p, "wb") as dst:
                dst.write(chunk)
            parts.append((p, len(chunk)))
            i += 1
    log("split: %d parts (chunk=%dMB)" % (len(parts), CHUNK // 2**20))
    return parts


def upload_part(idx, path, size):
    name = os.path.basename(path)
    dest = "%s/%s" % (T_ROOT, name)
    for attempt in range(6):
        if not t_alive() and not wait_t(120):
            continue
        try:
            if os.path.exists(dest):
                try:
                    if os.path.getsize(dest) == size:
                        log("part%02d already on T" % idx)
                        return True
                except OSError:
                    pass
            shutil.copyfile(path, dest)
        except OSError as ex:
            log("part%02d copy err %s" % (idx, str(ex)[:80]))
            wait_t(60)
            continue
        # poll visibility
        t0 = time.time()
        while time.time() - t0 < 300:
            try:
                if os.path.exists(dest) and os.path.getsize(dest) == size:
                    log("part%02d OK %.1fMB (attempt %d, %.0fs)"
                        % (idx, size / 2**20, attempt + 1, time.time() - t0))
                    return True
            except OSError:
                pass
            if not t_alive():
                break
            time.sleep(3)
        log("part%02d attempt %d: not visible in 300s" % (idx, attempt + 1))
    return False


def main():
    os.makedirs(TMP_ROOT, exist_ok=True)
    if not ensure_clone():
        log("ABORT clone failed")
        return 1
    if not ensure_tar():
        log("ABORT tar failed")
        return 1
    total = os.path.getsize(LOCAL_TAR)
    parts = split_parts()
    ok_parts = 0
    for i, (p, sz) in enumerate(parts):
        if upload_part(i, p, sz):
            ok_parts += 1
    log("parts uploaded: %d/%d" % (ok_parts, len(parts)))
    if ok_parts != len(parts):
        log("INCOMPLETE — rerun to resume")
        return 1
    # manifest
    digest = sha256_file(LOCAL_TAR)
    man = {
        "slug": SLUG, "url": URL, "tar_bytes": total, "sha256": digest,
        "parts": [{"name": os.path.basename(p), "bytes": sz}
                  for p, sz in parts],
        "reassemble": "sort part files by name, then concat: "
                      "cat ag-grid__ag-grid.tar.gz.part* > "
                      "ag-grid__ag-grid.tar.gz",
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    mpath = os.path.join(TMP_ROOT, "ag-grid__ag-grid.tar.gz.parts.json")
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(man, f, indent=1)
    dest = "%s/ag-grid__ag-grid.tar.gz.parts.json" % T_ROOT
    for attempt in range(5):
        if not t_alive():
            wait_t(90)
        try:
            shutil.copyfile(mpath, dest)
            t0 = time.time()
            while time.time() - t0 < 120:
                if os.path.exists(dest) and \
                        os.path.getsize(dest) == os.path.getsize(mpath):
                    log("MANIFEST OK on T")
                    return 0
                time.sleep(3)
        except OSError as ex:
            log("manifest err %s" % str(ex)[:80])
    log("MANIFEST upload failed")
    return 1


if __name__ == "__main__":
    sys.exit(main())

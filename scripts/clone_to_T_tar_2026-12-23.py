# -*- coding: utf-8 -*-
"""CAD690 remaining -> T: drive via tar.gz (2026-12-23).

Kyun tar.gz: T: = TeraBox Drive (rclone SMB mount). Wahan git clone fail
hota hai (chmod config.lock) aur robocopy se hazaaron chhoti files
upload karna bahut slow hai (~55KB/s). Single-file copy 9.5MB/s verify
hua (50MB in 5.2s). Is liye: LOCAL par git clone -> tar.gz (poora clone
.git ke sath, lossless) -> single file T:/OKTIMAS_REPOS/<slug>.tar.gz ->
size verify -> local clean.

Ye wahi convention hai jo baaki sessions T: par use kar rahe hain
(OKTIMAS_TARBALLS / OKTIMAS_REPOS_500D18 mein <owner>__<repo>.tar.gz).

Inputs:  docs/repo_queue_parts/cad690_remaining_2026-12-20.txt (62)
Outputs: docs/repo_queue_parts/clone_T_tar_2026-12-23.txt
"""
import datetime
import json
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time


def force_rmtree(path):
    """Windows par git objects read-only hote hain — shutil.rmtree
    ignore_errors inhe chhod deta tha (space waste). chmod onerror se
    force delete."""
    def onerr(func, p, exc):
        try:
            os.chmod(p, stat.S_IWRITE)
            func(p)
        except Exception:
            pass
    for _ in range(2):
        if not os.path.exists(path):
            return
        try:
            shutil.rmtree(path, onerror=onerr)
        except Exception:
            pass
    if os.path.exists(path):
        shutil.rmtree(path, ignore_errors=True)

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST_FILE = os.path.join(HERE, "docs", "repo_queue_parts",
                         "cad690_remaining_2026-12-20.txt")
LOG_FILE = os.path.join(HERE, "docs", "repo_queue_parts",
                        "clone_T_tar_2026-12-23.txt")
MANIFEST = os.path.join(HERE, "docs", "repo_queue_parts",
                        "clone_T_manifest_2026-12-23.jsonl")
T_ROOT = os.environ.get("CAD690_T_ROOT", "T:/OKTIMAS_REPOS")
TMP_ROOT = os.path.join(tempfile.gettempdir(), "okt_clone_tmp")
BUDGET = 15 * 1024 ** 3
GIT = r"C:\Program Files\Git\cmd\git.exe"
TAR = r"C:\Windows\System32\tar.exe"
CLONE_TIMEOUT = int(os.environ.get("CAD690_CLONE_TIMEOUT", "420"))

ENV_FIX = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
           "GCM_INTERACTIVE": "never"}

URL_OVERRIDES = {
    "zolko-123__freecad_assembly4":
        "https://github.com/leoheck/FreeCAD_Assembly4.1",
    "radiusdesk__radiusdesk": "https://github.com/RADIUSdesk/rd",
    "openloyalty__openloyalty":
        "https://github.com/kwarambatendai/openloyalty",
    "scikit-fem__scikit-fem": "https://github.com/kinnala/scikit-fem",
    # webis-de/resiliparse 404 (moved) -> chatnoir-eu/chatnoir-resiliparse
    "webis-de__resiliparse":
        "https://github.com/chatnoir-eu/chatnoir-resiliparse",
    # AI4Bharat/IndicBART 404 -> org ka current repo AI4Bharat/indic-bart
    "ai4bharat__indicbart": "https://github.com/AI4Bharat/indic-bart",
}
SKIP_REASONS = {
    "rowanz__hellaswag":
        "BLOCKED: GitHub DMCA takedown, HTTP 403 (2026-09-14-wikihow)",
}


def parse_list(path):
    items = []
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or line.startswith("#") or " -> " not in line:
            continue
        slug, url = line.split(" -> ", 1)
        items.append((slug.strip(), url.strip()))
    return items


def dir_size(path):
    tot = 0
    for r, ds, fs in os.walk(path):
        for f in fs:
            try:
                tot += os.path.getsize(os.path.join(r, f))
            except OSError:
                pass
    return tot


def t_exists(path, tries=4):
    for k in range(tries):
        try:
            return os.path.exists(path)
        except OSError:
            time.sleep(2)
    return False


def t_isdir(path, tries=4):
    for k in range(tries):
        try:
            return os.path.isdir(path)
        except OSError:
            time.sleep(2)
    return False


def make_tar(local_dir, out_tar):
    """tar.exe (bsdtar) se tar.gz — contents root par (./...)."""
    if os.path.exists(out_tar):
        os.remove(out_tar)
    r = subprocess.run([TAR, "-czf", out_tar, "-C", local_dir, "."],
                       capture_output=True, text=True, timeout=1200)
    return r.returncode == 0, (r.stderr or "")[-200:]


def t_alive():
    try:
        return os.path.isdir(T_ROOT)
    except OSError:
        return False


def wait_t(seconds=60):
    """TeraBox mount kabhi kabhi gir jata hai — intezaar karo wapas aane ka."""
    waited = 0
    while waited < seconds:
        if t_alive():
            return True
        time.sleep(3)
        waited += 3
    return t_alive()


def copy_verify(local_tar, dest_tar):
    """Single file copy to T: + size verify.

    2026-12-23 finding: rclone (TeraBox) write-back cache hai — copyfile
    turant return karta hai (cache write), asli cloud upload background
    mein chalta hai aur file T: listing mein DERR SE (30s-3min+) dikhti
    hai. Pehle 3s mein check kar ke recopy kar dete the -> upload restart
    + FAIL. Ab: ek hi copy, phir size match tak POLL (10 min tak).
    """
    want = os.path.getsize(local_tar)
    for attempt in range(2):
        try:
            shutil.copyfile(local_tar, dest_tar)
        except OSError as ex:
            print("  copyfile err: %s" % ex, flush=True)
            if not t_alive():
                wait_t(60)
            continue
        t0 = time.time()
        while time.time() - t0 < 600:
            try:
                if os.path.exists(dest_tar):
                    got = os.path.getsize(dest_tar)
                    if got == want:
                        return True, want
            except OSError:
                pass
            if not t_alive():
                wait_t(60)
            time.sleep(5)
    return False, want


def main():
    items = parse_list(sys.argv[1] if len(sys.argv) > 1 else LIST_FILE)
    os.makedirs(TMP_ROOT, exist_ok=True)
    if not os.path.isfile(TAR):
        TAR_FALLBACK = True  # python tarfile fallback niche
    ok = skip = fail = blocked = 0
    used = 0
    stopped = None
    with open(LOG_FILE, "a", encoding="utf-8", buffering=1) as log:
        log.write("\n== T: TAR RUN %s ==\n"
                  % datetime.datetime.now().isoformat())
        log.write("list=%s items=%d budget=%.1fGB target=%s\n"
                  % (LIST_FILE, len(items), BUDGET / 1e9, T_ROOT))
        log.flush()
        for i, (slug, url) in enumerate(items, 1):
            if not t_alive():
                wait_t(60)
                if not t_alive():
                    stopped = ("T-missing", i)
                    log.write("%d STOP T-missing (TeraBox mount gone)\n" % i)
                    break
            if used >= BUDGET:
                stopped = ("chunk-15gb-full", i)
                log.write("%d STOP chunk-full used=%.2fGB\n"
                          % (i, used / 1e9))
                break
            if slug in SKIP_REASONS:
                blocked += 1
                log.write("%d SKIP %s %s\n" % (i, slug, SKIP_REASONS[slug]))
                continue
            real_url = URL_OVERRIDES.get(slug, url)
            tar_dest = os.path.join(T_ROOT, slug + ".tar.gz")
            dir_dest = os.path.join(T_ROOT, slug)
            # already done? (tar beh maujood ya extracted git dir)
            if t_exists(tar_dest):
                try:
                    if os.path.getsize(tar_dest) > 1000:
                        skip += 1
                        log.write("%d SKIP tar-already-on-T %s\n"
                                  % (i, slug))
                        continue
                except OSError:
                    pass
            if t_isdir(os.path.join(dir_dest, ".git")) and \
                    t_exists(os.path.join(dir_dest, ".git", "HEAD")):
                skip += 1
                log.write("%d SKIP dir-already-on-T %s\n" % (i, slug))
                continue
            local = os.path.join(TMP_ROOT, slug)
            need_clone = not (os.path.isdir(os.path.join(local, ".git")) and
                              os.path.isfile(os.path.join(local, ".git",
                                                          "HEAD")))
            lf = shutil.disk_usage(TMP_ROOT).free
            if need_clone and lf < 250 * 1024 * 1024:
                stopped = ("local-disk-low", i)
                log.write("%d STOP local-disk-low free=%.0fMB\n"
                          % (i, lf / 2**20))
                break
            t0 = time.time()
            lfs_skip = False
            if need_clone:
                if os.path.isdir(local):
                    force_rmtree(local)
                env = dict(os.environ)
                env.update(ENV_FIX)
                try:
                    r = subprocess.run(
                        [GIT, "clone", "--depth", "1", "--single-branch",
                         real_url, local],
                        capture_output=True, text=True,
                        timeout=CLONE_TIMEOUT, env=env)
                except subprocess.TimeoutExpired:
                    fail += 1
                    log.write("%d TIMEOUT %ds %s (%s)\n"
                              % (i, CLONE_TIMEOUT, slug, real_url))
                    force_rmtree(local)
                    continue
                if r.returncode != 0 and "lfs" in (
                        (r.stderr or "") + (r.stdout or "")).lower():
                    # upstream LFS object missing (404) etc. — retry bina
                    # LFS smudge ke (LFS pointer files ke sath clone complete)
                    force_rmtree(local)
                    env2 = dict(env)
                    env2["GIT_LFS_SKIP_SMUDGE"] = "1"
                    try:
                        r = subprocess.run(
                            [GIT, "clone", "--depth", "1", "--single-branch",
                             real_url, local],
                            capture_output=True, text=True,
                            timeout=CLONE_TIMEOUT, env=env2)
                        lfs_skip = (r.returncode == 0)
                    except subprocess.TimeoutExpired:
                        fail += 1
                        log.write("%d TIMEOUT %ds %s (%s)\n"
                                  % (i, CLONE_TIMEOUT, slug, real_url))
                        force_rmtree(local)
                        continue
                if r.returncode != 0:
                    fail += 1
                    err = (r.stderr or r.stdout or "")[-200:].replace("\n", " ")
                    log.write("%d FAIL %s rc=%d %s\n"
                              % (i, slug, r.returncode, err))
                    force_rmtree(local)
                    continue
            sz = dir_size(local)
            local_tar = os.path.join(TMP_ROOT, slug + ".tar.gz")
            if os.path.isfile(local_tar) and os.path.getsize(local_tar) > 1000:
                # resume: pichli run ka banaya hua tar maujood hai — reuse
                ok_tar, err = True, ""
            else:
                try:
                    ok_tar, err = make_tar(local, local_tar)
                except Exception as ex:
                    ok_tar, err = False, str(ex)[:120]
            if not ok_tar:
                fail += 1
                log.write("%d FAIL-tar %s %s\n" % (i, slug, err))
                force_rmtree(local)
                continue
            tsz = os.path.getsize(local_tar)
            try:
                with open(MANIFEST, "a", encoding="utf-8") as mf:
                    mf.write(json.dumps({
                        "slug": slug, "tar_bytes": tsz,
                        "clone_bytes": sz, "url": real_url,
                        "sub": slug in URL_OVERRIDES,
                    }) + "\n")
            except OSError:
                pass
            okc, want = copy_verify(local_tar, tar_dest)
            if okc:
                ok += 1
                used += tsz
                log.write("%d OK %s tar=%.1fMB (%.0fs%s%s%s)\n"
                          % (i, slug, tsz / 1e6, time.time() - t0,
                             ", sub-url" if slug in URL_OVERRIDES else "",
                             ", lfs-skip" if lfs_skip else "",
                             ", clone=%.1fMB" % (sz / 1e6)))
                if slug in URL_OVERRIDES:
                    log.write("    url_override: %s -> %s\n"
                              % (url, real_url))
            else:
                fail += 1
                log.write("%d FAIL-copy %s tar=%.1fMB (size verify fail)\n"
                          % (i, slug, tsz / 1e6))
            # local cleanup
            try:
                os.remove(local_tar)
            except OSError:
                pass
            force_rmtree(local)
            log.flush()
            if i % 10 == 0:
                print("progress %d/%d ok=%d skip=%d fail=%d blocked=%d "
                      "used=%.2fGB" % (i, len(items), ok, skip, fail,
                                       blocked, used / 1e9), flush=True)
        log.write("== T: TAR RUN END ok=%d skip=%d fail=%d blocked=%d "
                  "used=%.2fGB%s ==\n"
                  % (ok, skip, fail, blocked, used / 1e9,
                     " stop=%s" % (stopped,) if stopped else ""))
        log.flush()
    print(json.dumps({"ok": ok, "skip": skip, "fail": fail,
                      "blocked": blocked, "used_gb": round(used / 1e9, 2),
                      "stopped": stopped}))


if __name__ == "__main__":
    main()

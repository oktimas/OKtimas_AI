# -*- coding: utf-8 -*-
"""CAD690 remaining repos -> T: drive clone driver (2026-12-23).

Hassan ka hukam: "jahan se rokhe the wahin se start ho jao, aur jo karna
hai T: me karna hai."

T: TeraBox Drive (SMB `//server/TeraBox Drive`) hai — wahan `git clone`
seedha fail hota hai: "error: chmod on .../.git/config.lock failed ...
fatal: could not set 'core.filemode' to 'false'" (git init bhi wahi error).
Is liye: LOCAL Par clone (C: temp, NTFS), phir robocopy se T: par copy,
phir verify (.git/HEAD), phir local temp delete.

Inputs:  docs/repo_queue_parts/cad690_remaining_2026-12-20.txt (62 entries)
Outputs: docs/repo_queue_parts/clone_T_2026-12-23.txt (line-buffered log)
Override URLs: jin repos ke upstream gayab/renamed ho gaye (404) unke
closest live repo (documented, tracker mein note).
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST_FILE = os.path.join(HERE, "docs", "repo_queue_parts",
                        "cad690_remaining_2026-12-20.txt")
LOG_FILE = os.path.join(HERE, "docs", "repo_queue_parts",
                        "clone_T_2026-12-23.txt")
T_ROOT = os.environ.get("CAD690_T_ROOT", "T:/OKTIMAS_REPOS")
TMP_ROOT = os.path.join(tempfile.gettempdir(), "okt_clone_tmp")
BUDGET = 15 * 1024 ** 3  # 15GB chunk budget (Hassan rule)
GIT = r"C:\Program Files\Git\cmd\git.exe"
CLONE_TIMEOUT = int(os.environ.get("CAD690_CLONE_TIMEOUT", "420"))

ENV_FIX = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
           "GCM_INTERACTIVE": "never"}

# Upstream 404 (verified 2026-12-20 via GitHub API) -> closest live repo.
URL_OVERRIDES = {
    # Zolko-123 account 404; community continuation of Assembly4
    "zolko-123__freecad_assembly4":
        "https://github.com/leoheck/FreeCAD_Assembly4.1",
    # RADIUSdesk/radiusdesk 404; org ka current main repo
    "radiusdesk__radiusdesk": "https://github.com/RADIUSdesk/rd",
    # OpenLoyalty org 404; same project (Divante Open Loyalty) ka live copy
    "openloyalty__openloyalty":
        "https://github.com/kwarambatendai/openloyalty",
    # 'scikit-fem' org exists nahi; canonical repo kinnala/scikit-fem hai
    "scikit-fem__scikit-fem": "https://github.com/kinnala/scikit-fem",
}
# Clone nahi ho sakta — wajah log karo (koi replacement nahi).
SKIP_REASONS = {
    "rowanz__hellaswag":
        "BLOCKED: GitHub DMCA takedown, HTTP 403 (2026-09-14-wikihow)",
}
# Giants (GitHub API size 2026-12-23): orcaslicer 1.6GB, ag-grid 3.2GB.
# Local temp + rclone-spool space ke liye risky — baad mein tarball/stream
# phase mein handle honge. superslicer 482MB ab fit hota hai (C: 7.7GB).
DEFER_GIANTS = {"softfever__orcaslicer", "ag-grid__ag-grid"}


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


def exists_retry(path, tries=3):
    """T: SMB kabhi kabhi transient WinError 3 deta hai — retry."""
    for k in range(tries):
        try:
            return os.path.exists(path)
        except OSError:
            time.sleep(2)
    return False


def isdir_retry(path, tries=3):
    for k in range(tries):
        try:
            return os.path.isdir(path)
        except OSError:
            time.sleep(2)
    return False


def has_git_retry(path):
    return isdir_retry(os.path.join(path, ".git")) and \
        exists_retry(os.path.join(path, ".git", "HEAD"))


def robocopy(src, dst):
    r = subprocess.run(
        ["robocopy", src, dst, "/E", "/NFL", "/NDL", "/NJH", "/NJS", "/NP",
         "/R:2", "/W:3"],
        capture_output=True, text=True)
    return r.returncode  # < 8 = success


def copy_to_T(local, dest):
    """Robocopy se local -> T:; fail par shutil.copytree fallback."""
    for k in range(3):
        try:
            rc = robocopy(local, dest)
            if rc < 8 and has_git_retry(dest):
                return True, "robocopy rc=%d" % rc
            print("  robocopy try %d rc=%s" % (k + 1, rc), flush=True)
        except OSError as ex:
            print("  robocopy err:", ex, flush=True)
        time.sleep(2)
    try:
        if isdir_retry(dest):
            shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(local, dest)
        if has_git_retry(dest):
            return True, "copytree"
    except OSError as ex:
        print("  copytree err:", ex, flush=True)
    return False, "copy-failed"


def main():
    items = parse_list(LIST_FILE)
    os.makedirs(TMP_ROOT, exist_ok=True)
    # cleanup stale partial test artifacts on T: (humare apne leftovers)
    for junk in ("T:/OKTIMAS_REPOS/_copy_test", "T:/OKTIMAS_REPOS/_copy_test2",
                 "T:/OKTIMAS_REPOS/_init_test", "T:/OKTIMAS_REPOS/_git_test",
                 "T:/OKTIMAS_REPOS/_subst_test"):
        try:
            if os.path.isdir(junk):
                shutil.rmtree(junk, ignore_errors=True)
        except OSError:
            pass

    ok = skip = fail = blocked = 0
    used = 0
    stopped = None
    with open(LOG_FILE, "a", encoding="utf-8", buffering=1) as log:
        log.write("\n== T: CLONE RUN %s ==\n"
                  % datetime.datetime.now().isoformat())
        log.write("list=%s items=%d budget=%.1fGB target=%s\n"
                  % (LIST_FILE, len(items), BUDGET / 1e9, T_ROOT))
        log.flush()
        for i, (slug, url) in enumerate(items, 1):
            if used >= BUDGET:
                stopped = ("chunk-15gb-full", i)
                log.write("%d STOP chunk-full used=%.2fGB\n" % (i, used / 1e9))
                break
            if slug in SKIP_REASONS:
                blocked += 1
                log.write("%d SKIP %s %s\n" % (i, slug, SKIP_REASONS[slug]))
                continue
            if slug in DEFER_GIANTS:
                log.write("%d DEFER giant %s (baad ke tarball/stream phase)\n"
                          % (i, slug))
                continue
            real_url = URL_OVERRIDES.get(slug, url)
            dest = os.path.join(T_ROOT, slug)
            if has_git_retry(dest):
                skip += 1
                log.write("%d SKIP already-cloned-on-T %s\n" % (i, slug))
                continue
            # local space check (C: temp) — 250MB floor
            lf = shutil.disk_usage(TMP_ROOT).free
            if lf < 250 * 1024 * 1024:
                stopped = ("local-disk-low", i)
                log.write("%d STOP local-disk-low free=%.0fMB\n"
                          % (i, lf / 2**20))
                break
            local = os.path.join(TMP_ROOT, slug)
            if os.path.isdir(local):
                shutil.rmtree(local, ignore_errors=True)
            env = dict(os.environ)
            env.update(ENV_FIX)
            t0 = time.time()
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
                if os.path.isdir(local):
                    shutil.rmtree(local, ignore_errors=True)
                continue
            if r.returncode != 0:
                fail += 1
                err = (r.stderr or r.stdout or "")[-200:].replace("\n", " ")
                log.write("%d FAIL %s rc=%d %s\n"
                          % (i, slug, r.returncode, err))
                if os.path.isdir(local):
                    shutil.rmtree(local, ignore_errors=True)
                continue
            sz = dir_size(local)
            # destination par partial dir ho to hatao (humara apna adhura clone)
            if isdir_retry(dest):
                shutil.rmtree(dest, ignore_errors=True)
            okc, how = copy_to_T(local, dest)
            if okc:
                ok += 1
                used += sz
                log.write("%d OK %s %.1fMB (%.0fs, %s, used=%.2fGB%s)\n"
                          % (i, slug, sz / 1e6, time.time() - t0, how,
                             used / 1e9,
                             " [substitute url]" if slug in URL_OVERRIDES else ""))
                if slug in URL_OVERRIDES:
                    log.write("    url_override: %s -> %s\n"
                              % (url, real_url))
            else:
                fail += 1
                log.write("%d FAIL-copy %s (local clone ok %.1fMB; %s)\n"
                          % (i, slug, sz / 1e6, how))
            shutil.rmtree(local, ignore_errors=True)
            log.flush()
            if i % 10 == 0:
                print("progress %d/%d ok=%d skip=%d fail=%d blocked=%d "
                      "used=%.2fGB" % (i, len(items), ok, skip, fail,
                                       blocked, used / 1e9), flush=True)
        log.write("== T: CLONE RUN END ok=%d skip=%d fail=%d blocked=%d "
                  "used=%.2fGB%s ==\n"
                  % (ok, skip, fail, blocked, used / 1e9,
                     " stop=%s" % (stopped,) if stopped else ""))
        log.flush()
    print(json.dumps({"ok": ok, "skip": skip, "fail": fail,
                      "blocked": blocked, "used_gb": round(used / 1e9, 2),
                      "stopped": stopped}))


if __name__ == "__main__":
    main()

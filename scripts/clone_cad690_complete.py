# -*- coding: utf-8 -*-
"""Complete CAD-690 clone driver — 100% completion goal.

Hassan ka hukam (2026-12-09): saari 690 repos verify karo, jo clone na hui
unki list banao, ik-ik kar ke SARI 100% clone karo. Time ki fikar nahi.

Ye purane batch_clone_cad690.py se alag: wo sirf summary ke TOTALLY NEW
(10) entries leta tha; ye har 690 URL ko teeno clone-homes par check karta
hai aur jo bhi asal mein KAHIN nahi hai use D: par clone karta hai.

Homes order: C:/repos/cad690, C:/repos, D:/OKTIMAS_REPOS
Status classes:
  CLONED            — kisi home par valid .git
  SOURCE_NO_GIT     — dir + content hai magar .git missing (repair baad)
  MISSING           — asal mein clone nahi hui (ye list clone hogi)
  DEAD_URL          — github par repo exist nahi karti / URL repo nahi hai
"""
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(HERE, "docs", "repo_queue_parts",
                    "batch_cad690_list_2026-12-07.txt")
STATUS = os.path.join(HERE, "docs", "repo_queue_parts",
                      "cad690_complete_status_%s.txt"
                      % datetime.now(timezone.utc).strftime("%Y-%m-%d"))
MISSING = os.path.join(HERE, "docs", "repo_queue_parts",
                       "cad690_missing_%s.txt"
                       % datetime.now(timezone.utc).strftime("%Y-%m-%d"))

TARGET = os.environ.get("CAD690_TARGET", r"D:\OKTIMAS_REPOS")
MIN_FREE = int(os.environ.get("CAD690_MIN_FREE_MB", "300")) * 2**20
PER_REPO_TIMEOUT = 300

GIT = r"C:\Program Files\Git\cmd\git.exe"
if not os.path.isfile(GIT):
    GIT = r"C:\Program Files\Git\bin\git.exe"

ENV_FIX = {
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_ASKPASS": "echo",
    "GCM_INTERACTIVE": "never",
}

# Ye particular URLs github repos nahi hain (sirf websites/services/apis)
# ya kabhi exist hi nahi kari — clone mumkin nahi, honest verdict.
DEAD_URLS = {
    "https://github.com/islamic-network/api.aladhan.com",  # rc=128 not found
}


def parse_list():
    txt = open(LIST, encoding="utf-8", errors="replace").read()
    urls = []
    for line in txt.splitlines():
        m = re.search(r"(https?://\S+)", line.strip())
        if m and "github.com" in m.group(1):
            urls.append(m.group(1).rstrip(".,);"))
    return urls


def slug_of(url):
    owner, _, name = url.split("/github.com/")[1].partition("/")
    name = name.split("/")[0]
    return (owner + "__" + name).lower()


def homes():
    out = []
    for h in (os.path.join(HERE, "repos", "cad690"),
              os.path.join(HERE, "repos"),
              TARGET):
        if os.path.isdir(h):
            out.append(h)
    return out


def classify(url, homes):
    """Return ('CLONED', where) | ('SOURCE_NO_GIT', where) | ('MISSING', None)."""
    slug = slug_of(url)
    for h in homes:
        p = os.path.join(h, slug)
        if not os.path.isdir(p):
            continue
        if os.path.isdir(os.path.join(p, ".git")):
            return "CLONED", p
        # content present?
        try:
            entries = [e for e in os.listdir(p)]
        except OSError:
            entries = []
        if entries:
            return "SOURCE_NO_GIT", p
    return "MISSING", None


def main():
    urls = parse_list()
    hms = homes()
    logf = open(STATUS, "a", encoding="utf-8")
    logf.write("\n== COMPLETE RUN %s ==\n"
               % datetime.now(timezone.utc).isoformat())

    cloned = src_no_git = missing = dead = 0
    missing_rows = []
    for url in urls:
        if url in DEAD_URLS:
            dead += 1
            logf.write("DEAD %s\n" % url)
            continue
        st, where = classify(url, hms)
        if st == "CLONED":
            cloned += 1
        elif st == "SOURCE_NO_GIT":
            src_no_git += 1
            logf.write("NOGIT %s -> %s\n" % (url, where))
        else:
            missing += 1
            missing_rows.append((slug_of(url), url))

    logf.write("summary total=%d cloned=%d no_git=%d missing=%d dead=%d\n"
               % (len(urls), cloned, src_no_git, missing, dead))
    logf.flush()

    with open(MISSING, "w", encoding="utf-8") as f:
        f.write("# CAD690 missing repos to clone (%d)\n" % len(missing_rows))
        for slug, url in missing_rows:
            f.write("%s -> %s\n" % (slug, url))
    print("audit: total=%d cloned=%d no_git=%d missing=%d dead=%d"
          % (len(urls), cloned, src_no_git, missing, dead))
    print("missing list:", MISSING)

    # --- clone loop for truly missing ---
    logf.write("\n== CLONE PHASE ==\n")
    logf.flush()
    ok = fail = 0
    for i, (slug, url) in enumerate(missing_rows, 1):
        tgt = os.path.join(TARGET, slug)
        if os.path.isdir(tgt) and os.path.isdir(os.path.join(tgt, ".git")):
            logf.write("%d/%d SKIP %s\n" % (i, len(missing_rows), slug))
            ok += 1
            continue
        fr = shutil.disk_usage(TARGET).free
        if fr < MIN_FREE:
            logf.write("%d/%d STOP disk-guard free=%.0fMB\n"
                       % (i, len(missing_rows), fr / 2**20))
            break
        env = dict(os.environ)
        env.update(ENV_FIX)
        cmd = [GIT, "clone", "--depth", "1", "--single-branch", url, tgt]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=PER_REPO_TIMEOUT, env=env)
            if r.returncode == 0:
                ok += 1
                logf.write("%d/%d OK %s\n" % (i, len(missing_rows), slug))
            else:
                fail += 1
                err = (r.stderr or "").strip().splitlines()
                logf.write("%d/%d FAIL %s rc=%d %s\n"
                           % (i, len(missing_rows), slug, r.returncode,
                              err[-1][:200] if err else "no stderr"))
                if os.path.isdir(tgt):
                    shutil.rmtree(tgt, onerror=lambda *a: None)
        except subprocess.TimeoutExpired:
            fail += 1
            logf.write("%d/%d TIMEOUT %s (%ds)\n"
                       % (i, len(missing_rows), slug, PER_REPO_TIMEOUT))
            if os.path.isdir(tgt):
                shutil.rmtree(tgt, onerror=lambda *a: None)
        logf.flush()
        if i % 25 == 0:
            print("progress %d/%d ok=%d fail=%d" % (i, len(missing_rows), ok, fail))

    logf.write("CLONE SUMMARY ok=%d fail=%d free=%.0fMB\n"
               % (ok, fail, shutil.disk_usage(TARGET).free / 2**20))
    logf.flush()
    print("CLONE SUMMARY ok=%d fail=%d" % (ok, fail))


if __name__ == "__main__":
    main()

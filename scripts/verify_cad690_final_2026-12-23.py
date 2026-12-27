# -*- coding: utf-8 -*-
"""Final CAD690 verification (2026-12-23).

690-list ke har URL ke liye dekhta hai ke wo KAHIN bhi cloned hai ya nahi:
  - CLONED_DIR : kisi bhi OKTIMAS_REPOS home par <slug>/.git maujood
                 (D:/OKTIMAS_REPOS, E:/OKTIMAS_REPOS, project repos)
  - CLONED_TAR : T:/OKTIMAS_REPOS/<slug>.tar.gz maujood (size > 1000)
                 — TeraBox par git nahi chalta; tar.gz = poora clone .git
                 ke sath (clone_to_T_tar driver banata hai)
  - MISSING    : kahin nahi

Output: docs/repo_queue_parts/cad690_final_audit_2026-12-23.txt
        + summary stdout
"""
import os
import re
import shutil
import string

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(HERE, "docs", "repo_queue_parts",
                    "batch_cad690_list_2026-12-07.txt")
OUT = os.path.join(HERE, "docs", "repo_queue_parts",
                   "cad690_final_audit_2026-12-23.txt")
T_ROOT = os.environ.get("CAD690_T_ROOT", "T:/OKTIMAS_REPOS")
DEAD = {"https://github.com/islamic-network/api.aladhan.com"}
BLOCKED = {"rowanz__hellaswag": "DMCA takedown 403"}


def urls690():
    txt = open(LIST, encoding="utf-8", errors="replace").read()
    out = []
    for line in txt.splitlines():
        m = re.search(r"(https?://\S+)", line.strip())
        if m and "github.com" in m.group(1):
            out.append(m.group(1).rstrip(".,);"))
    return out


def slug(u):
    o, _, n = u.split("/github.com/")[1].partition("/")
    return (o + "__" + n.split("/")[0]).lower()


def main():
    urls = urls690()
    # dir-with-.git homes (fast listdir preload)
    homes = [os.path.join(HERE, "repos", "cad690"),
             os.path.join(HERE, "repos")]
    for L in string.ascii_uppercase:
        p = L + ":/OKTIMAS_REPOS"
        if os.path.isdir(p):
            homes.append(p)
    dir_idx = {}  # slug -> has_git
    for h in homes:
        try:
            names = os.listdir(h)
        except OSError:
            continue
        for n in names:
            k = n.lower()
            g = os.path.isdir(os.path.join(h, n, ".git"))
            if g or k not in dir_idx:
                dir_idx[k] = dir_idx.get(k, False) or g
    # tarballs on T:
    tar_sizes = {}
    try:
        for n in os.listdir(T_ROOT):
            if n.lower().endswith(".tar.gz"):
                k = n[:-7].lower()
                try:
                    tar_sizes[k] = os.path.getsize(os.path.join(T_ROOT, n))
                except OSError:
                    tar_sizes[k] = -1
    except OSError:
        pass
    # chunked uploads (<slug>.part00.. + manifest json) — count as tar
    chunked = {}
    try:
        for n in os.listdir(T_ROOT):
            nl = n.lower()
            if ".part" in nl and not nl.endswith(".json"):
                base = nl.split(".part")[0]
                chunked[base] = chunked.get(base, 0) + 1
    except OSError:
        pass

    rows = []
    counts = {"CLONED_DIR": 0, "CLONED_TAR": 0, "MISSING": 0,
              "DEAD": 0, "BLOCKED": 0}
    for u in urls:
        s = slug(u)
        if u in DEAD:
            st = "DEAD"
        elif s in BLOCKED:
            st = "BLOCKED"
        elif dir_idx.get(s):
            st = "CLONED_DIR"
        elif tar_sizes.get(s, 0) > 1000 or chunked.get(s, 0) >= 2:
            st = "CLONED_TAR"
        else:
            st = "MISSING"
        counts[st] += 1
        rows.append((st, s, u,
                     tar_sizes.get(s, 0) if st == "CLONED_TAR" else 0))

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("CAD690 FINAL AUDIT 2026-12-23\n")
        f.write("total=%d %s\n\n" % (len(urls), counts))
        for st in ("MISSING", "CLONED_TAR", "CLONED_DIR", "BLOCKED", "DEAD"):
            f.write("== %s (%d) ==\n"
                    % (st, sum(1 for r in rows if r[0] == st)))
            for r in rows:
                if r[0] == st:
                    extra = (" %.1fMB" % (r[3] / 2**20)) if r[3] else ""
                    f.write("%s%s -> %s\n" % (r[1], extra, r[2]))
            f.write("\n")

    print("TOTAL=%d" % len(urls))
    for k, v in counts.items():
        print("  %-12s %d" % (k, v))
    print("written:", OUT)
    if counts["MISSING"]:
        print("MISSING:")
        for st, s, u, _ in rows:
            if st == "MISSING":
                print("  ", s)


if __name__ == "__main__":
    main()

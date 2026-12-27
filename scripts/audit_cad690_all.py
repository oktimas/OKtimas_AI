# -*- coding: utf-8 -*-
"""Full audit of the CAD/CNC 690-list: which repos are cloned, which are not.

Hassan ka hukam 2026-12-09: "saari repos verify karo, jo clone na hoi unki
list banao, ik-ik kar ke sari 100% clone karo."

Checks every candidate home: D:/OKTIMAS_REPOS, repos/cad690, repos/.
Writes docs/repo_queue_parts/audit_cad690_cloned_<date>.txt with the full
per-repo status, plus prints a short summary.
"""
import os
import re
import shutil
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(HERE, "docs", "repo_queue_parts",
                    "batch_cad690_list_2026-12-07.txt")
OUT = os.path.join(HERE, "docs", "repo_queue_parts",
                   "audit_cad690_cloned_%s.txt"
                   % datetime.now(timezone.utc).strftime("%Y-%m-%d"))

GIT_BIN = None
for cand in (r"C:\Program Files\Git\cmd\git.exe",
             r"C:\Program Files\Git\bin\git.exe"):
    if os.path.isfile(cand):
        GIT_BIN = cand
        break


def parse_list():
    txt = open(LIST, encoding="utf-8", errors="replace").read()
    urls = []
    for line in txt.splitlines():
        m = re.search(r"(https?://\S+)", line.strip())
        if m:
            url = m.group(1).rstrip(".,);")
            if "github.com" in url:
                urls.append(url)
    return urls


def slug_of(url):
    owner, _, name = url.split("/github.com/")[1].partition("/")
    name = name.split("/")[0]
    return (owner + "__" + name).lower(), owner, name


def is_git_repo(p):
    return os.path.isdir(os.path.join(p, ".git"))


def main():
    urls = parse_list()
    homes = [os.path.join(HERE, "repos", "cad690"),
             os.path.join(HERE, "repos"),
             r"D:\OKTIMAS_REPOS"]
    homes = [h for h in homes if os.path.isdir(h)]

    rows = []
    for u in urls:
        slug, owner, name = slug_of(u)
        found = []
        for h in homes:
            p = os.path.join(h, slug)
            if is_git_repo(p):
                found.append(p)
        rows.append((slug, owner, name, u, found))

    n_cloned = sum(1 for r in rows if r[4])
    n_not = len(rows) - n_cloned

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("CAD690 audit %s\n" % datetime.now(timezone.utc).isoformat())
        f.write("total=%d cloned=%d not_cloned=%d\n\n"
                % (len(rows), n_cloned, n_not))
        f.write("== NOT CLONED =\n")
        for slug, owner, name, u, found in rows:
            if not found:
                f.write("%s -> %s\n" % (slug, u))
        f.write("\n== CLONED =\n")
        for slug, owner, name, u, found in rows:
            if found:
                f.write("%s -> %s\n" % (slug, u))

    print("total=%d cloned=%d not_cloned=%d" % (len(rows), n_cloned, n_not))
    print("out:", OUT)

    # disk size of each clone home
    for h in homes:
        try:
            total = 0
            for entry in os.listdir(h):
                p = os.path.join(h, entry)
                if os.path.isfile(p):
                    total += os.path.getsize(p)
                else:
                    for r, ds, fs in os.walk(p):
                        for f in fs:
                            try:
                                total += os.path.getsize(os.path.join(r, f))
                            except OSError:
                                pass
            print("home %-40s size=%.2fGB" % (h, total / 2**30))
        except OSError as e:
            print("home %-40s err=%s" % (h, e))

    for d in ("C:/", "D:/"):
        u = shutil.disk_usage(d)
        print("disk %s free=%.2fGB" % (d, u.free / 2**30))


if __name__ == "__main__":
    main()

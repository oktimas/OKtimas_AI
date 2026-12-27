# -*- coding: utf-8 -*-
"""CAD690 accurate audit across ALL clone homes (2026-12-20, fast version).

Hassan ka hukam: jahan se roka tha wahin se shuru + 15-15GB storage chunks.

Homes checked: project repos/, D:/OKTIMAS_REPOS, E:/OKTIMAS_REPOS,
P:/OKTIMAS_REPOS, Y:/OKTIMAS_REPOS + har mapped drive letter ka
OKTIMAS_REPOS agar maujood ho.

Performance: har home ki listdir EK dafa (dict slug->path), phir lookup
O(1) — network drives par per-URL isdir calls nahi.

Classes per URL:
  CLONED     -> kisi bhi home par <slug>/.git maujood
  NOGIT      -> dir + content hai magar .git nahi (repair = re-clone)
  MISSING    -> kahin nahi hai
Output: docs/repo_queue_parts/cad690_remaining_2026-12-20.txt
        (NOGIT + MISSING pools -> sirf ye clone hone hain)
"""
import os
import re
import string

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(HERE, "docs", "repo_queue_parts",
                    "batch_cad690_list_2026-12-07.txt")
OUT = os.path.join(HERE, "docs", "repo_queue_parts",
                   "cad690_remaining_2026-12-20.txt")
DEAD = {"https://github.com/islamic-network/api.aladhan.com"}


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


def clone_homes():
    homes = [os.path.join(HERE, "repos", "cad690"),
             os.path.join(HERE, "repos")]
    for L in string.ascii_uppercase:
        if L == "C":
            continue
        p = L + ":/OKTIMAS_REPOS"
        if os.path.isdir(p):
            homes.append(p)
    return [h for h in homes if os.path.isdir(h)]


def main():
    urls = urls690()
    homes = clone_homes()
    # preload listings: slug -> list of (home, is_git)
    index = {}
    for h in homes:
        try:
            names = os.listdir(h)
        except OSError:
            continue
        for n in names:
            key = n.lower()
            p = os.path.join(h, n)
            is_git = os.path.isdir(os.path.join(p, ".git"))
            index.setdefault(key, []).append((p, is_git))

    cloned, nogit, missing, dead = [], [], [], []
    nogit_where = {}
    for u in urls:
        if u in DEAD:
            dead.append(u)
            continue
        s = slug(u)
        hits = index.get(s, [])
        if any(g for _, g in hits):
            cloned.append(u)
        elif hits:
            nogit.append(u)
            nogit_where[u] = hits[0][0]
        else:
            missing.append(u)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# CAD690 remaining to clone (2026-12-20) "
                "nogit=%d missing=%d dead=%d\n"
                % (len(nogit), len(missing), len(dead)))
        for u in nogit + missing:
            f.write("%s -> %s\n" % (slug(u), u))

    print("homes:", len(homes))
    for h in homes:
        print("  ", h)
    print("TOTAL=%d CLONED=%d NOGIT=%d MISSING=%d DEAD=%d REMAINING=%d"
          % (len(urls), len(cloned), len(nogit), len(missing), len(dead),
             len(nogit) + len(missing)))
    print("written:", OUT)
    if nogit:
        print("NOGIT:", ", ".join(slug(u) for u in nogit))
    if missing:
        print("MISSING:", ", ".join(slug(u) for u in missing))


if __name__ == "__main__":
    main()

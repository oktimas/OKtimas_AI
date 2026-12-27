# -*- coding: utf-8 -*-
"""Duplicate check for Hassan's CAD/CNC 690-list (2026-12-07).

Follows the batch_911 pattern: list order par sab repos check karo against
  1) existing shallow clones on D:/OKTIMAS_REPOS (owner__name dirs)
  2) master queue docs/oktimas_repo_queue.json (key or url)
Output: docs/repo_queue_parts/batch_cad690_summary_2026-12-07.txt
Append-only; koi status mutation nahi, sirf report likhta hai.
"""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(HERE, "docs", "repo_queue_parts", "batch_cad690_list_2026-12-07.txt")
OUT = os.path.join(HERE, "docs", "repo_queue_parts", "batch_cad690_summary_2026-12-07.txt")
QUEUE = os.path.join(HERE, "docs", "oktimas_repo_queue.json")
D_ROOT = r"D:\OKTIMAS_REPOS"


def slugify(owner, name):
    return (owner + "__" + name).lower()


def main():
    rows = []
    for line in open(LIST, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        num, _, rest = line.partition(". ")
        url_start = rest.find("https://github.com/")
        if url_start == -1:
            continue
        label = rest[:url_start].strip().rstrip(":")
        url = rest[url_start:].strip()
        path = url.split("github.com/", 1)[1].strip("/")
        owner, _, name = path.partition("/")
        rows.append((int(num), label, url, slugify(owner, name)))
    rows.sort(key=lambda r: r[0])

    queued = set()
    if os.path.exists(QUEUE):
        for e in json.load(open(QUEUE, encoding="utf-8")):
            queued.add((e.get("key") or "").lower())
            u = (e.get("url") or "").lower()
            if "github.com/" in u:
                queued.add(u.split("github.com/", 1)[1].rstrip("/").lower())

    cloned = set()
    if os.path.isdir(D_ROOT):
        cloned = {d.lower() for d in os.listdir(D_ROOT)}

    already_cloned, already_queued, totally_new = [], [], []
    for (num, label, url, slug) in rows:
        path_key = url.split("github.com/", 1)[1].lower()
        if slug in cloned:
            already_cloned.append((num, label, slug))
        elif path_key in queued:
            already_queued.append((num, label, url))
        else:
            totally_new.append((num, label, url))

    lines = []
    lines.append("CAD/CNC 690-list duplicate check (2026-12-07)")
    lines.append(
        "total=%d already_cloned_on_D=%d already_queued=%d new=%d"
        % (len(rows), len(already_cloned), len(already_queued), len(totally_new))
    )
    lines.append("")
    lines.append("== ALREADY CLONED ON D: (%d) ==" % len(already_cloned))
    for num, label, slug in already_cloned:
        lines.append("%d. %s -> %s" % (num, label, slug))
    lines.append("")
    lines.append("== ALREADY IN MASTER QUEUE (%d) ==" % len(already_queued))
    for num, label, url in already_queued:
        lines.append("%d. %s -> %s" % (num, label, url))
    lines.append("")
    lines.append("== TOTALLY NEW (%d) ==" % len(totally_new))
    for num, label, url in totally_new:
        lines.append("%d. %s -> %s" % (num, label, url))
    lines.append("")
    lines.append("== REMAINING CANDIDATES NOT MATCHED (regex misses) (%d) ==")
    seen = {n for (n, _, _, _) in rows}
    misses = [
        ln.strip()
        for ln in open(LIST, encoding="utf-8")
        if ln.strip() and int(ln.split(".", 1)[0]) not in seen
    ]
    lines[-1] = lines[-1] % len(misses)
    lines.extend(misses)
    open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print("total=%d cloned_D=%d queued=%d new=%d regex_miss=%d"
          % (len(rows), len(already_cloned), len(already_queued),
             len(totally_new), len(misses)))


if __name__ == "__main__":
    main()

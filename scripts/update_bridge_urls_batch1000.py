# -*- coding: utf-8 -*-
import json, os, re
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
CACHE = os.path.join(DOCS, "repo_batch1000_name_search_2026-12-08.json")
BRAIN = os.path.join(BASE, "brain")

cache = json.load(open(CACHE, encoding="utf-8"))["results"]
changed_files = 0
for old_repo, res in cache.items():
    if not res.get("found"):
        continue
    new_canonical = res["new_repo"]
    # bridge filename from old slug
    slug = old_repo.split("/")[-1]
    fname = slug.lower().replace("-", "_").replace(".", "_") + "_integration.py"
    path = os.path.join(BRAIN, fname)
    if not os.path.exists(path):
        continue
    old_url = "https://github.com/" + old_repo
    new_url = "https://github.com/" + new_canonical
    if old_url == new_url:
        continue
    with open(path, encoding="utf-8") as fh:
        src = fh.read()
    if old_url not in src and old_repo not in src:
        continue
    new_src = src.replace(old_url, new_url)
    # also replace bare owner/repo references in "Original:" maybe already covered by url
    # replace repo field in info dict if quoted old repo
    new_src = new_src.replace('"%s"' % old_repo, '"%s"' % new_canonical)
    new_src = new_src.replace("'%s'" % old_repo, "'%s'" % new_canonical)
    if new_src != src:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(new_src)
        changed_files += 1
print("updated bridge files:", changed_files)

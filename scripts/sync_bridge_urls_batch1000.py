# -*- coding: utf-8 -*-
import json, os, re
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
QUEUE = os.path.join(DOCS, "oktimas_repo_queue.json")
BRAIN = os.path.join(BASE, "brain")

queue = json.load(open(QUEUE, encoding="utf-8"))
batch = [e for e in queue if any("batch_user_1000" in (s.get("source") or "") for s in (e.get("sources") or []))]

# slug -> best available entry (prefer available statuses)
def is_avail(e):
    return e.get("status") != "UNAVAILABLE_UPSTREAM"

by_slug = {}
for e in batch:
    slug = (e.get("repo") or "").split("/")[-1].lower().replace("-", "_")
    # also key by original slug? We'll key by current slug
    cur = by_slug.get(slug)
    if cur is None or (is_avail(e) and not is_avail(cur)):
        by_slug[slug] = e

# Also build mapping from old slug (from cache) to canonical? Use cache for old slugs
import json as _j
cache = _j.load(open(os.path.join(DOCS, "repo_batch1000_name_search_2026-12-08.json"), encoding="utf-8"))["results"]
oldslug_to_canonical = {}
for old_repo, res in cache.items():
    if res.get("found"):
        old_slug = old_repo.split("/")[-1].lower().replace("-", "_")
        oldslug_to_canonical[old_slug] = res["new_repo"] if False else None
# We'll use queue canonical by matching slug of new repo
# Build old_slug -> new canonical via cache canonical
for old_repo, res in cache.items():
    if res.get("found"):
        old_slug = old_repo.split("/")[-1].lower().replace("-", "_")
        oldslug_to_canonical[old_slug] = res["canonical"]

updated = 0
for fn in os.listdir(BRAIN):
    if not fn.endswith("_integration.py"):
        continue
    slug = fn[:-len("_integration.py")]
    path = os.path.join(BRAIN, fn)
    with open(path, encoding="utf-8") as fh:
        src = fh.read()
    if "github.com" not in src:
        continue
    # determine canonical url for this slug
    canonical = None
    # 1. from old slug mapping (cache)
    if slug in oldslug_to_canonical and oldslug_to_canonical[slug]:
        canonical = oldslug_to_canonical[slug]
    # 2. from queue by current slug
    if canonical is None and slug in by_slug:
        canonical = by_slug[slug].get("canonical_repo") or by_slug[slug].get("repo")
    if not canonical:
        continue
    new_url = "https://github.com/" + canonical
    # replace all github.com/... URLs
    new_src = re.sub(r"https://github\.com/[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+", new_url, src)
    if new_src != src:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(new_src)
        updated += 1
print("synced bridge files:", updated)

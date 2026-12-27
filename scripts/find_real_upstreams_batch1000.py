# -*- coding: utf-8 -*-
"""Find real upstream repos for the batch's UNAVAILABLE_UPSTREAM entries.

Uses the authenticated GitHub API (token from env or git credential store).
- org/user repos via core API (5000/hour)
- search via search API (30/min)
License + archived status come straight from the API response, so no HTML
scrape is needed.

Cache: docs/repo_batch1000_name_search_2026-12-08.json
Apply: --apply updates docs/oktimas_repo_queue.json (only batch rows that got a
verified real upstream).

Usage:
    python -B scripts/find_real_upstreams_batch1000.py [--limit N] [--apply] [--refresh]
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
QUEUE = os.path.join(DOCS, "oktimas_repo_queue.json")
MISSING_CSV = os.path.join(DOCS, "repo_batch1000_missing_upstream.csv")
CACHE = os.path.join(DOCS, "repo_batch1000_name_search_2026-12-08.json")
SOURCE_TAG = "batch_user_1000_2026-12-08"

STOPWORDS = {"ai", "agent", "agents", "core", "os", "app", "the", "a", "lib", "sdk"}


def get_token():
    for var in ("GITHUB_TOKEN", "GH_TOKEN", "GITHUB_PAT"):
        t = os.environ.get(var)
        if t:
            return t.strip()
    # git credential store
    try:
        proc = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            capture_output=True, text=True, timeout=10, cwd=BASE,
        )
        for line in proc.stdout.splitlines():
            if line.startswith("password="):
                return line.split("=", 1)[1].strip()
    except Exception:
        pass
    return None


TOKEN = get_token()
if not TOKEN:
    raise SystemExit("No GitHub token found (env or git credential store).")


def api_get(path, params=None):
    url = "https://api.github.com" + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Authorization": "token " + TOKEN,
        "Accept": "application/vnd.github+json",
        "User-Agent": "OKTIMAS-repo-search/2.0",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as fh:
            data = json.loads(fh.read().decode("utf-8"))
            return fh.status, data
    except urllib.error.HTTPError as exc:
        try:
            body = json.loads(exc.read().decode("utf-8"))
        except Exception:
            body = {}
        return exc.code, body
    except Exception as exc:
        return 0, {"error": str(exc)}


def meaningful_tokens(s):
    toks = re.split(r"[-_\s]+", s.lower())
    return set(t for t in toks if len(t) > 2 and t not in STOPWORDS)


def name_overlap(slug, candidate_repo):
    s = slug.lower().replace("-", "").replace("_", "")
    c = candidate_repo.lower().replace("-", "").replace("_", "")
    if s == c:
        return 4
    if len(s) >= 4 and (s in c or c in s):
        return 3
    st = meaningful_tokens(slug)
    ct = meaningful_tokens(candidate_repo)
    if st and ct and (st & ct):
        return 2
    st2 = set(re.split(r"[-_\s]+", slug.lower()))
    ct2 = set(re.split(r"[-_\s]+", candidate_repo.lower()))
    if st2 & ct2:
        return 1
    return 0


def org_or_user_repos(owner):
    for path in ("/orgs/%s/repos" % owner, "/users/%s/repos" % owner):
        status, data = api_get(path, {"per_page": "100", "sort": "stars", "direction": "desc"})
        if status == 200 and isinstance(data, list) and data:
            return data
        if status == 404:
            continue
        # rate limit handling
        if status in (403, 429):
            time.sleep(10)
    return []


def search_repos(query):
    status, data = api_get("/search/repositories", {
        "q": query + " in:name",
        "sort": "stars",
        "order": "desc",
        "per_page": "15",
    })
    if status == 200 and isinstance(data, dict):
        return data.get("items", [])
    if status in (403, 429):
        time.sleep(15)
    return []


def find_real(old_repo, human_name):
    owner, _, slug = old_repo.partition("/")
    if not slug:
        slug = old_repo
    candidates = {}  # full_name -> repo dict

    # 1. org/user repos (core API) when owner present
    if owner:
        repos = org_or_user_repos(owner)
        for r in repos:
            if name_overlap(slug, r.get("name", "")) >= 1:
                candidates[r["full_name"]] = r

    # 2. search by slug
    for r in search_repos(slug):
        if name_overlap(slug, r.get("name", "")) >= 1:
            candidates[r["full_name"]] = r

    # 3. fallback search by human name
    if not candidates and human_name:
        for r in search_repos(human_name):
            if name_overlap(slug, r.get("name", "")) >= 1:
                candidates[r["full_name"]] = r

    if not candidates:
        return None, None

    # sort by overlap desc, then stars desc
    def key(kv):
        fn, r = kv
        return (name_overlap(slug, r.get("name", "")), r.get("stargazers_count", 0))

    ordered = sorted(candidates.items(), key=key, reverse=True)
    for full_name, r in ordered:
        if full_name.lower() == old_repo.lower():
            continue
        # verify existence via core API (cheap, authoritative)
        st, rd = api_get("/repos/" + full_name)
        if st == 200 and isinstance(rd, dict):
            return full_name, rd
        time.sleep(0.3)
    return None, None


def row_from_repo(repo_dict):
    lic = None
    lic_name = None
    l = repo_dict.get("license")
    if isinstance(l, dict):
        lic = l.get("spdx_id") or l.get("key")
        lic_name = l.get("name")
    if lic in (None, "", "NOASSERTION"):
        lic = None
    return {
        "status": "ok",
        "canonical": repo_dict["full_name"],
        "redirected": False,
        "license": lic,
        "license_name": lic_name,
        "archived": bool(repo_dict.get("archived")),
        "http": 200,
        "error": None,
    }


def classify(row):
    if row["status"] != "ok":
        why = ("http-%s" % row["http"]) if row["http"] else (row.get("error") or "unknown")
        return "UNAVAILABLE_UPSTREAM", None, "upstream check: not reachable (%s)" % why
    lic = row.get("license")
    note = []
    if row.get("redirected"):
        note.append("renamed upstream -> %s" % row["canonical"])
    if row.get("archived"):
        note.append("upstream archived")
    if lic:
        return ("ARCHIVED_UPSTREAM_ADAPTER_ADDED" if row["archived"]
                else "LICENSE_VERIFIED_ADAPTER_ADDED"), lic, "; ".join(note)
    return ("ARCHIVED_UPSTREAM_ADAPTER_ADDED" if row["archived"]
            else "ADAPTER_ADDED_NO_LICENSE_FILE"), "NOASSERTION", "; ".join(note)


def batch_entries(queue):
    out = []
    for e in queue:
        for s in (e.get("sources") or []):
            if SOURCE_TAG in (s.get("source") or ""):
                out.append(e)
                break
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    missing_rows = list(csv.DictReader(open(MISSING_CSV, encoding="utf-8")))
    queue = json.load(open(QUEUE, encoding="utf-8"))
    batch = batch_entries(queue)
    by_repo = {e["repo"]: e for e in batch}
    targets = []
    for r in missing_rows:
        repo = r["repo"]
        e = by_repo.get(repo)
        if e is None or e.get("status") != "UNAVAILABLE_UPSTREAM":
            continue
        targets.append((repo, r.get("name") or "", e))
    print("targets (still unavailable batch): %d" % len(targets), flush=True)

    cache = {}
    if os.path.exists(CACHE) and not args.refresh:
        try:
            cache = json.load(open(CACHE, encoding="utf-8")).get("results", {})
        except Exception:
            cache = {}
    print("cached: %d" % len(cache), flush=True)

    pending = [t for t in targets if t[0] not in cache]
    if args.limit:
        pending = pending[:args.limit]
    print("pending: %d" % len(pending), flush=True)

    def save_cache():
        tmp = CACHE + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"checked_ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                       "results": cache}, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, CACHE)

    done = 0
    found = 0
    for old_repo, human_name, entry in pending:
        print("processing", old_repo, flush=True)
        try:
            new_repo, repo_dict = find_real(old_repo, human_name)
        except Exception as exc:
            cache[old_repo] = {"old_repo": old_repo, "found": False, "error": str(exc)[:200]}
            done += 1
            if done % 10 == 0:
                print("done %d/%d (found %d)" % (done, len(pending), found), flush=True)
                save_cache()
            continue
        if new_repo is not None:
            found += 1
            row = row_from_repo(repo_dict)
            cache[old_repo] = {
                "old_repo": old_repo,
                "found": True,
                "new_repo": new_repo,
                "canonical": row["canonical"],
                "license": row.get("license"),
                "archived": row.get("archived"),
                "redirected": False,
            }
        else:
            cache[old_repo] = {"old_repo": old_repo, "found": False, "new_repo": None}
        done += 1
        if done % 10 == 0 or done == len(pending):
            print("done %d/%d (found %d)" % (done, len(pending), found), flush=True)
            save_cache()
        time.sleep(0.5)

    save_cache()
    total_found = sum(1 for v in cache.values() if v.get("found"))
    print("CACHE TOTAL found: %d / %d" % (total_found, len(cache)), flush=True)

    if args.apply:
        stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        changed = 0
        by_repo2 = {e["repo"]: e for e in batch}
        for old_repo, res in cache.items():
            if not res.get("found"):
                continue
            entry = by_repo2.get(old_repo)
            if entry is None:
                continue
            new_repo = res["new_repo"]
            st, rd = api_get("/repos/" + new_repo)
            if st != 200 or not isinstance(rd, dict):
                continue
            row = row_from_repo(rd)
            status, lic, note = classify(row)
            new_canonical = row["canonical"]
            entry["repo"] = new_canonical
            entry["url"] = "https://github.com/" + new_canonical
            entry["key"] = new_canonical.lower()
            entry["status"] = status
            entry["license"] = lic
            entry["canonical_repo"] = new_canonical
            entry["upstream_archived"] = bool(row.get("archived"))
            entry["upstream_checked_ts"] = stamp
            n = (entry.get("note") or "") + " | name-search: " + (note or "")
            entry["note"] = n.strip(" |")
            l = rd.get("license")
            if isinstance(l, dict) and l.get("name"):
                entry["license_name"] = l["name"]
            changed += 1
        tmp = QUEUE + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(queue, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, QUEUE)
        print("APPLIED: updated %d batch entries" % changed, flush=True)


if __name__ == "__main__":
    main()

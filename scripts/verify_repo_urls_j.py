"""Wave J intake verification: live URL + canonical rename + license per repo.

Reads scripts/_user_list_j.json, checks every github URL (follows renames),
parses the license label from the repo page, and writes docs/repo_url_check_j.json.

Usage:
    python -B scripts/verify_repo_urls_j.py [--limit N] [--workers 4]
"""
from __future__ import annotations

import argparse
import concurrent.futures as futures
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DOCS = os.path.join(BASE, "docs")
OUT = os.path.join(DOCS, "repo_url_check_j.json")
UA = {"User-Agent": "Mozilla/5.0 (compatible; OKTIMAS-repo-check/1.0)"}

SPDX_PAT = re.compile(r'"license":\{"spdxId":"([^"]*)","name":"([^"]*)"\}')
LIC_PAT = re.compile(r'>([A-Za-z0-9.\-+ ]{2,40} license)</a>')
CANON_PAT = re.compile(r'<link rel="canonical" href="https://github\.com/([^"/]+/[^"/?#]+)"', re.I)
ARCHIVED = re.compile(r"repository has been archived|This repository was archived", re.I)


def fetch(url: str):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as fh:
        return fh.geturl(), fh.read().decode("utf-8", "replace")


def check(repo: str):
    url = "https://github.com/" + repo
    row = {"repo": repo, "url": url, "status": "unknown", "canonical": repo,
           "license": "unverified", "archived": False}
    try:
        final, html = fetch(url)
    except urllib.error.HTTPError as exc:
        row["status"] = "http-%d" % exc.code
        return row
    except Exception as exc:  # noqa: BLE001
        row["status"] = "error: %s" % exc
        return row
    m = CANON_PAT.search(html)
    canonical = m.group(1) if m else final.split("github.com/", 1)[-1]
    canonical = canonical.strip("/")
    row["canonical"] = canonical
    row["status"] = "ok"
    row["redirected"] = canonical.lower() != repo.lower()
    spdx = SPDX_PAT.search(html)
    if spdx and spdx.group(1).strip():
        row["license"] = spdx.group(1).strip()
        row["license_name"] = re.sub(r"\s+", " ", spdx.group(2)).strip()
    else:
        lic = LIC_PAT.search(html)
        if lic:
            label = re.sub(r"\s+", " ", lic.group(1)).strip()
            label = re.sub(r"\s+license$", "", label, flags=re.I).strip(" -—")
            if 1 < len(label) <= 60:
                row["license"] = label
    row["archived"] = bool(ARCHIVED.search(html))
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    if args.report:
        data = json.load(open(OUT, encoding="utf-8"))
        for r in data["rows"]:
            print(r["status"], r["repo"], "->", r["canonical"], "|", r["license"],
                  "| archived" if r["archived"] else "")
        return 0

    rows = json.load(open(os.path.join(HERE, "_user_list_j.json"), encoding="utf-8"))
    cache = {}
    if os.path.exists(OUT) and not args.refresh:
        cache = {r["repo"]: r for r in json.load(open(OUT, encoding="utf-8"))["rows"]}

    pending = [(n, name, repo) for n, name, repo in rows if repo not in cache]
    if args.limit:
        pending = pending[: args.limit]
    print("pending:", len(pending), "cached:", len(cache), flush=True)

    done = 0
    with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(check, repo): (n, name, repo) for n, name, repo in pending}
        for fut in futures.as_completed(futs):
            n, name, repo = futs[fut]
            try:
                row = fut.result()
            except Exception as exc:  # noqa: BLE001
                row = {"repo": repo, "url": "https://github.com/" + repo,
                       "status": "error: %s" % exc, "canonical": repo,
                       "license": "unverified", "archived": False}
            row["num"] = n
            row["name"] = name
            cache[repo] = row
            done += 1
            if done % 10 == 0 or done == len(pending):
                print("checked %d/%d" % (done, len(pending)), flush=True)
                json.dump({"rows": list(cache.values())}, open(OUT, "w", encoding="utf-8", newline="\n"),
                          indent=1, ensure_ascii=False)

    ordered = [cache[r] for _n, _name, r in rows if r in cache]
    json.dump({"rows": ordered}, open(OUT, "w", encoding="utf-8", newline="\n"),
              indent=1, ensure_ascii=False)

    bad = [r for r in ordered if r["status"] != "ok"]
    renamed = [r for r in ordered if r.get("redirected")]
    arch = [r for r in ordered if r["archived"]]
    lic = [r for r in ordered if r["license"] != "unverified"]
    print("total %d | ok %d | bad %d | renamed %d | archived %d | license found %d"
          % (len(ordered), len(ordered) - len(bad), len(bad), len(renamed), len(arch), len(lic)))
    for r in bad:
        print("  BAD", r["repo"], r["status"])
    return 0


if __name__ == "__main__":
    sys.exit(main())

# -*- coding: utf-8 -*-
"""Discover, verify and add a new ~500-repo AI-agent batch to OKTIMAS.

Same pipeline as the 2026-12-08 batch, but discovery comes from the
authenticated GitHub API instead of a pasted user table:

  1. search topics/keywords (ai-agents, mcp, rag, llm, automation, ...)
  2. drop repos already in docs/oktimas_repo_queue.json (dedupe on owner/repo)
  3. verify every candidate with GET /repos/{full_name} (core API)
  4. write docs/repo_queue_parts/batch_user_500_2026-12-09.csv
  5. append verified rows to the queue with license + status already set

Usage:
    python -B scripts/add_repo_batch_500.py --discover
    python -B scripts/add_repo_batch_500.py --apply
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
QUEUE = os.path.join(DOCS, "oktimas_repo_queue.json")
CACHE = os.path.join(DOCS, "repo_batch500_discovery_2026-12-09.json")
CSV_PATH = os.path.join(DOCS, "repo_queue_parts", "batch_user_500_2026-12-09.csv")
SOURCE = "docs/repo_queue_parts/batch_user_500_2026-12-09"

QUERIES = [
    ("topic:ai-agents", "AI Agent"),
    ("topic:agent", "AI Agent"),
    ("topic:autonomous-agents", "AI Agent"),
    ("topic:multi-agent", "AI Agent"),
    ("topic:llm-agents", "AI Agent"),
    ("topic:agentic-ai", "AI Agent"),
    ("topic:ai-agent", "AI Agent"),
    ("topic:mcp", "MCP"),
    ("topic:model-context-protocol", "MCP"),
    ("mcp server in:name,description", "MCP"),
    ("topic:llm", "LLM Infra"),
    ("topic:rag", "RAG"),
    ("topic:retrieval-augmented-generation", "RAG"),
    ("topic:vector-database", "Vector DB"),
    ("topic:embeddings", "Embeddings"),
    ("topic:llmops", "LLMOps"),
    ("topic:prompt-engineering", "Prompt"),
    ("topic:generative-ai", "GenAI"),
    ("topic:ai-tools", "AI Tools"),
    ("topic:browser-automation", "Automation"),
    ("topic:computer-use", "Automation"),
    ("topic:workflow-automation", "Automation"),
    ("topic:ai", "AI"),
    ("topic:machine-learning", "ML"),
    ("topic:deep-learning", "ML"),
    ("topic:speech-recognition", "Speech"),
    ("topic:text-to-speech", "Speech"),
    ("topic:ocr", "Vision"),
    ("topic:computer-vision", "Vision"),
    ("topic:observability", "Ops"),
    ("topic:data-engineering", "Data"),
    ("topic:automation", "Automation"),
    ("agent framework in:name,description", "AI Agent"),
    ("llm framework in:name,description", "LLM Infra"),
]


def get_token():
    for var in ("GITHUB_TOKEN", "GH_TOKEN", "GITHUB_PAT"):
        t = os.environ.get(var)
        if t:
            return t.strip()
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
        "User-Agent": "OKTIMAS-repo-search/3.0",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as fh:
            return fh.status, json.loads(fh.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            body = json.loads(exc.read().decode("utf-8"))
        except Exception:
            body = {}
        return exc.code, body
    except Exception as exc:  # noqa: BLE001
        return 0, {"error": str(exc)}


def norm_key(repo):
    s = (repo or "").strip().lower()
    s = re.sub(r"^https?://(www\.)?github\.com/", "", s)
    return s.strip("/ ")


def queue_keys():
    queue = json.load(open(QUEUE, encoding="utf-8"))
    keys = set()
    for e in queue:
        for k in (e.get("key"), e.get("repo"), e.get("url")):
            n = norm_key(k)
            if n:
                keys.add(n)
                if "/" in n:
                    keys.add("/".join(n.split("/")[:2]))
    return keys, queue


def clean(text, limit=110):
    t = (text or "").replace("\r", " ").replace("\n", " ").replace(",", ";")
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > limit:
        t = t[:limit].rsplit(" ", 1)[0]
    return t


def discover(target):
    known, queue = queue_keys()
    print("queue entries: %d | known keys: %d" % (len(queue), len(known)), flush=True)

    found = {}
    for query, category in QUERIES:
        if len(found) >= target * 2:
            break
        for page in (1, 2):
            params = {"q": query + " stars:>=100", "sort": "stars",
                      "order": "desc", "per_page": "100", "page": str(page)}
            status, data = api_get("/search/repositories", params)
            if status == 403 or status == 429:
                print("search rate limited, sleep 20s", flush=True)
                time.sleep(20)
                status, data = api_get("/search/repositories", params)
            if status != 200 or not isinstance(data, dict):
                print("  query failed (%s): %s" % (status, query), flush=True)
                break
            items = data.get("items") or []
            new_here = 0
            for r in items:
                fn = r.get("full_name") or ""
                key = norm_key(fn)
                if not key or "/" not in key:
                    continue
                if key in known or key in found:
                    continue
                if r.get("fork") or r.get("archived"):
                    continue
                if (r.get("size") or 0) < 20:
                    continue
                found[key] = {
                    "repo": r.get("full_name"),
                    "name": r.get("name") or key.split("/")[-1],
                    "desc": clean(r.get("description") or ""),
                    "category": category,
                    "stars": r.get("stargazers_count") or 0,
                    "query": query,
                    "license": ((r.get("license") or {}) or {}).get("spdx_id"),
                    "license_name": ((r.get("license") or {}) or {}).get("name"),
                    "archived": bool(r.get("archived")),
                }
                new_here += 1
            print("  %-46s page %d: %3d new (total %d)" % (query, page, new_here, len(found)),
                  flush=True)
            if len(items) < 100:
                break
            time.sleep(2.5)
        time.sleep(2.5)

    ordered = sorted(found.values(), key=lambda r: r["stars"], reverse=True)
    print("candidates after dedupe: %d" % len(ordered), flush=True)

    verified, rejected = [], []
    for i, row in enumerate(ordered[: target * 2], 1):
        status, data = api_get("/repos/" + row["repo"])
        if status == 403 or status == 429:
            time.sleep(20)
            status, data = api_get("/repos/" + row["repo"])
        if status == 200 and isinstance(data, dict):
            lic = (data.get("license") or {}) or {}
            row["license"] = lic.get("spdx_id") if lic.get("spdx_id") not in (None, "", "NOASSERTION") else None
            row["license_name"] = lic.get("name")
            row["archived"] = bool(data.get("archived"))
            row["verified"] = True
            verified.append(row)
        else:
            rejected.append({"repo": row["repo"], "http": status})
        if i % 50 == 0:
            print("verified %d/%d (ok %d)" % (i, min(len(ordered), target * 2), len(verified)),
                  flush=True)
        time.sleep(0.12)

    chosen = verified[:target]
    payload = {
        "checked_ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "queries": len(QUERIES),
        "candidates": len(ordered),
        "verified": len(verified),
        "rejected": rejected,
        "chosen": chosen,
    }
    tmp = CACHE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp, CACHE)

    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    with open(CSV_PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# User repo batch 2026-12-09 (AI agent / MCP / RAG / LLM / automation wave, "
                 "discovered + API-verified)\n")
        for num, row in enumerate(chosen, 1):
            fh.write("%d,%s,https://github.com/%s,%s,%s\n" % (
                num, row["name"], row["repo"], row["desc"] or row["category"], row["category"]))

    print("verified: %d | rejected: %d | chosen: %d" % (len(verified), len(rejected), len(chosen)))
    print("wrote %s" % os.path.relpath(CSV_PATH, BASE))
    print("wrote %s" % os.path.relpath(CACHE, BASE))
    return 0


def classify(row):
    lic = row.get("license")
    if row.get("archived"):
        return "ARCHIVED_UPSTREAM_ADAPTER_ADDED", lic or "NOASSERTION"
    if lic:
        return "LICENSE_VERIFIED_ADAPTER_ADDED", lic
    return "ADAPTER_ADDED_NO_LICENSE_FILE", "NOASSERTION"


def apply():
    data = json.load(open(CACHE, encoding="utf-8"))
    chosen = data["chosen"]
    known, queue = queue_keys()
    next_id = max((e.get("queue_id") or 0) for e in queue) + 1
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()

    added = skipped = 0
    for num, row in enumerate(chosen, 1):
        key = norm_key(row["repo"])
        if key in known:
            skipped += 1
            continue
        status, lic = classify(row)
        entry = {
            "queue_id": next_id,
            "name": row["name"],
            "repo": row["repo"],
            "url": "https://github.com/" + row["repo"],
            "key": key,
            "sources": [{
                "source": SOURCE,
                "order": num,
                "original_number": str(num),
                "purpose": row.get("desc") or "",
                "category": row.get("category") or "",
                "note": "batch 2026-12-09; stars %s; discovered via %s" % (
                    row.get("stars"), row.get("query")),
            }],
            "status": status,
            "license": lic,
            "upstream_code_vendored": False,
            "note": "API-verified upstream 2026-12-09",
            "added_ts": now,
            "upstream_checked_ts": now,
            "canonical_repo": row["repo"],
            "upstream_archived": bool(row.get("archived")),
        }
        if row.get("license_name"):
            entry["license_name"] = row["license_name"]
        queue.append(entry)
        known.add(key)
        next_id += 1
        added += 1

    tmp = QUEUE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(queue, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp, QUEUE)
    print("added: %d | already in queue: %d | queue entries now: %d"
          % (added, skipped, len(queue)))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--discover", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--target", type=int, default=520)
    args = ap.parse_args()
    if args.discover:
        return discover(args.target)
    if args.apply:
        return apply()
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())

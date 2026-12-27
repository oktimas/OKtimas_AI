# -*- coding: utf-8 -*-
"""Discover, verify and add a second ~500-repo AI-agent batch to OKTIMAS.

Round 2 of the 2026-12-09 pipeline. Differences from round 1:
  * wide query set (coding agents, computer-use, RAG, inference, eval,
    sandbox, memory, MCP servers, speech, OCR, data extraction, ...)
  * no early stop, so every query actually runs
  * min 150 stars, so only strong / popular upstreams get in
  * own source tag, cache and CSV, so the two batches stay separate

Usage:
    python -B scripts/add_repo_batch_500_r2.py --discover
    python -B scripts/add_repo_batch_500_r2.py --apply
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
CACHE = os.path.join(DOCS, "repo_batch500r2_discovery_2026-12-09.json")
CSV_PATH = os.path.join(DOCS, "repo_queue_parts", "batch_user_500r2_2026-12-09.csv")
SOURCE = "docs/repo_queue_parts/batch_user_500r2_2026-12-09"
TAG = "batch_user_500r2_2026-12-09"
MIN_STARS = 150
PAGES = 3

QUERIES = [
    # agent frameworks / orchestration
    ("topic:ai-agents", "AI Agent"),
    ("topic:agent", "AI Agent"),
    ("topic:agents", "AI Agent"),
    ("topic:autonomous-agents", "AI Agent"),
    ("topic:multi-agent", "AI Agent"),
    ("topic:multiagent", "AI Agent"),
    ("topic:llm-agents", "AI Agent"),
    ("topic:agentic-ai", "AI Agent"),
    ("topic:agentic", "AI Agent"),
    ("topic:ai-agent", "AI Agent"),
    ("topic:agent-framework", "AI Agent"),
    ("topic:agentic-workflow", "AI Agent"),
    ("topic:agent-orchestration", "AI Agent"),
    ("topic:agents-framework", "AI Agent"),
    ("agent framework in:name,description", "AI Agent"),
    ("agentic in:name,description", "AI Agent"),
    # coding / terminal agents
    ("topic:ai-coding-assistant", "Coding Agent"),
    ("topic:coding-agent", "Coding Agent"),
    ("topic:code-generation", "Coding Agent"),
    ("topic:swe-bench", "Coding Agent"),
    ("topic:code-interpreter", "Coding Agent"),
    ("topic:terminal", "Coding Agent"),
    ("coding agent in:name,description", "Coding Agent"),
    ("autonomous coding in:name,description", "Coding Agent"),
    # MCP
    ("topic:mcp", "MCP"),
    ("topic:model-context-protocol", "MCP"),
    ("topic:mcp-server", "MCP"),
    ("topic:mcp-servers", "MCP"),
    ("topic:mcp-client", "MCP"),
    ("mcp server in:name,description", "MCP"),
    ("model context protocol in:name,description", "MCP"),
    # RAG / retrieval / memory
    ("topic:rag", "RAG"),
    ("topic:retrieval-augmented-generation", "RAG"),
    ("topic:graphrag", "RAG"),
    ("topic:agentic-rag", "RAG"),
    ("topic:vector-database", "Vector DB"),
    ("topic:vector-search", "Vector DB"),
    ("topic:embeddings", "Embeddings"),
    ("topic:semantic-search", "RAG"),
    ("topic:memory", "Memory"),
    ("topic:long-term-memory", "Memory"),
    ("rag framework in:name,description", "RAG"),
    # LLM infra / inference / serving
    ("topic:llm", "LLM Infra"),
    ("topic:llm-inference", "LLM Infra"),
    ("topic:inference-engine", "LLM Infra"),
    ("topic:llm-serving", "LLM Infra"),
    ("topic:llama", "LLM Infra"),
    ("topic:llmops", "LLMOps"),
    ("topic:fine-tuning", "Fine-tuning"),
    ("topic:quantization", "LLM Infra"),
    ("topic:llm-gateway", "LLM Infra"),
    ("llm inference in:name,description", "LLM Infra"),
    # evaluation / observability / guardrails
    ("topic:llm-evaluation", "Eval"),
    ("topic:evaluation", "Eval"),
    ("topic:observability", "Ops"),
    ("topic:guardrails", "Safety"),
    ("topic:red-teaming", "Safety"),
    ("topic:prompt-engineering", "Prompt"),
    ("topic:prompt-management", "Prompt"),
    # computer use / browser / automation
    ("topic:computer-use", "Automation"),
    ("topic:browser-use", "Automation"),
    ("topic:browser-automation", "Automation"),
    ("topic:web-agent", "Automation"),
    ("topic:web-agents", "Automation"),
    ("topic:workflow-automation", "Automation"),
    ("topic:automation", "Automation"),
    ("topic:rpa", "Automation"),
    ("topic:sandbox", "Sandbox"),
    ("topic:code-sandbox", "Sandbox"),
    ("browser agent in:name,description", "Automation"),
    # tools / data / documents
    ("topic:ai-tools", "AI Tools"),
    ("topic:tool-use", "AI Tools"),
    ("topic:function-calling", "AI Tools"),
    ("topic:document-parsing", "Data"),
    ("topic:ocr", "Vision"),
    ("topic:document-ai", "Data"),
    ("topic:pdf", "Data"),
    ("topic:web-scraping", "Data"),
    ("topic:data-extraction", "Data"),
    ("topic:data-engineering", "Data"),
    # speech / vision
    ("topic:speech-recognition", "Speech"),
    ("topic:asr", "Speech"),
    ("topic:text-to-speech", "Speech"),
    ("topic:voice-assistant", "Speech"),
    ("topic:computer-vision", "Vision"),
    ("topic:vision-language-model", "Vision"),
    ("topic:multimodal", "Vision"),
    # general AI
    ("topic:generative-ai", "GenAI"),
    ("topic:ai", "AI"),
    ("topic:machine-learning", "ML"),
    ("topic:deep-learning", "ML"),
    ("agent in:name,description stars:>=1000", "AI Agent"),
    ("autonomous in:name,description", "AI Agent"),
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
        "User-Agent": "OKTIMAS-repo-search/4.0",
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
    print("queries: %d | pages/query: %d | min stars: %d | target: %d"
          % (len(QUERIES), PAGES, MIN_STARS, target), flush=True)

    found = {}
    for query, category in QUERIES:
        new_total = 0
        for page in (1, 2, 3)[:PAGES]:
            params = {"q": "%s stars:>=%d" % (query, MIN_STARS), "sort": "stars",
                      "order": "desc", "per_page": "100", "page": str(page)}
            status, data = api_get("/search/repositories", params)
            if status in (403, 429):
                print("  search rate limited, sleep 20s", flush=True)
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
            new_total += new_here
            if len(items) < 100:
                break
            time.sleep(2.2)
        print("  %-52s new %4d (total %d)" % (query, new_total, len(found)), flush=True)
        time.sleep(1.6)

    ordered = sorted(found.values(), key=lambda r: r["stars"], reverse=True)
    print("candidates after dedupe: %d" % len(ordered), flush=True)

    pool = ordered[: target * 2]
    verified, rejected = [], []
    for i, row in enumerate(pool, 1):
        status, data = api_get("/repos/" + row["repo"])
        if status in (403, 429):
            time.sleep(20)
            status, data = api_get("/repos/" + row["repo"])
        if status == 200 and isinstance(data, dict):
            lic = (data.get("license") or {}) or {}
            row["license"] = lic.get("spdx_id") if lic.get("spdx_id") not in (None, "", "NOASSERTION") else None
            row["license_name"] = lic.get("name")
            row["archived"] = bool(data.get("archived"))
            row["stars"] = data.get("stargazers_count") or row.get("stars") or 0
            row["verified"] = True
            verified.append(row)
        else:
            rejected.append({"repo": row["repo"], "http": status})
        if i % 100 == 0:
            print("verified %d/%d (ok %d)" % (i, len(pool), len(verified)), flush=True)
        time.sleep(0.12)

    chosen = verified[:target]
    payload = {
        "checked_ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "tag": TAG,
        "queries": len(QUERIES),
        "min_stars": MIN_STARS,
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
        fh.write("# User repo batch round 2 2026-12-09 (strong AI agent / MCP / RAG / "
                 "inference / automation upstreams, discovered + API-verified)\n")
        for num, row in enumerate(chosen, 1):
            fh.write("%d,%s,https://github.com/%s,%s,%s\n" % (
                num, row["name"], row["repo"], row["desc"] or row["category"], row["category"]))

    print("verified: %d | rejected: %d | chosen: %d" % (len(verified), len(rejected), len(chosen)))
    print("wrote %s" % os.path.relpath(CSV_PATH, BASE))
    print("wrote %s" % os.path.relpath(CACHE, BASE))
    return 0


STRICT_CATEGORIES = {
    "AI Agent", "MCP", "RAG", "Coding Agent", "LLM Infra", "LLMOps", "GenAI",
    "Memory", "Embeddings", "Eval", "Prompt", "Safety", "Fine-tuning",
    "Vector DB", "AI Tools", "ML",
}

AI_HINTS = re.compile(
    r"\b(ai|a\.i\.|agent|agents|agentic|llm|llms|gpt|chatgpt|openai|anthropic|claude|gemini|mcp|"
    r"rag|retrieval|embedding|embeddings|vector|semantic|prompt|prompts|copilot|chatbot|neural|"
    r"inference|transformer|transformers|diffusion|fine-?tun\w*|machine learning|deep learning|"
    r"language model|vision|speech|ocr|autonomous|tool-?use|function calling|reasoning|"
    r"multimodal|generative|nlu|nlp|whisper|llama|mistral|qwen|huggingface|langchain|"
    r"llamaindex|autogen|crewai|langgraph|swe-?bench|vlm|vla)\b",
    re.I,
)


def is_relevant(row):
    if row.get("category") in STRICT_CATEGORIES:
        return True
    text = "%s %s" % (row.get("name") or "", row.get("desc") or "")
    return bool(AI_HINTS.search(text))


def filter_cache(target):
    data = json.load(open(CACHE, encoding="utf-8"))
    chosen = data["chosen"]
    keep = [r for r in chosen if is_relevant(r)]
    drop = [r for r in chosen if not is_relevant(r)]
    print("chosen: %d | relevant: %d | dropped as non-AI: %d" % (len(chosen), len(keep), len(drop)))
    for r in drop[:15]:
        print("   drop %-40s %s" % (r["repo"], (r.get("desc") or "")[:70]))
    if len(keep) < target:
        pool = data.get("verified")
        if not isinstance(pool, list):
            pool = []
        have = {(r.get("repo") or "").lower() for r in keep}
        for r in pool:
            if len(keep) >= target:
                break
            if (r.get("repo") or "").lower() in have:
                continue
            if is_relevant(r):
                keep.append(r)
                have.add((r.get("repo") or "").lower())
    keep = keep[:target]
    data["chosen"] = keep
    data["relevant_dropped"] = len(drop)
    tmp = CACHE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp, CACHE)

    with open(CSV_PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# User repo batch round 2 2026-12-09 (strong AI agent / MCP / RAG / "
                 "inference / automation upstreams, discovered + API-verified)\n")
        for num, row in enumerate(keep, 1):
            fh.write("%d,%s,https://github.com/%s,%s,%s\n" % (
                num, row["name"], row["repo"], row["desc"] or row["category"], row["category"]))
    print("chosen after filter: %d" % len(keep))
    print("rewrote %s" % os.path.relpath(CACHE, BASE))
    print("rewrote %s" % os.path.relpath(CSV_PATH, BASE))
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
                "note": "batch round 2 2026-12-09; stars %s; discovered via %s" % (
                    row.get("stars"), row.get("query")),
            }],
            "status": status,
            "license": lic,
            "upstream_code_vendored": False,
            "note": "API-verified upstream 2026-12-09 (round 2)",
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
    ap.add_argument("--filter", action="store_true")
    ap.add_argument("--target", type=int, default=520)
    args = ap.parse_args()
    if args.discover:
        return discover(args.target)
    if args.filter:
        return filter_cache(args.target)
    if args.apply:
        return apply()
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())

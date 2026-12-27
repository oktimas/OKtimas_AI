# -*- coding: utf-8 -*-
"""Top up the round-2 batch cache to the target with extra AI-only queries.

The main discovery run left 427 rows after the relevance filter. This script
runs a small set of AI-specific queries, verifies the results with the core
API and appends the relevant new repos to the cache `chosen` list.

Usage:
    python -B scripts/supplement_repo_batch_500_r2.py --target 520
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
for _p in (HERE, BASE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import add_repo_batch_500_r2 as m  # noqa: E402

QUERIES = [
    ("topic:llm-app", "LLM Infra"),
    ("topic:ai-assistant", "AI Agent"),
    ("topic:chatbot", "AI Agent"),
    ("topic:copilot", "Coding Agent"),
    ("topic:code-review", "Coding Agent"),
    ("topic:agent-memory", "Memory"),
    ("topic:tool-calling", "AI Tools"),
    ("topic:function-calling", "AI Tools"),
    ("topic:llamaindex", "RAG"),
    ("topic:langchain", "RAG"),
    ("topic:crewai", "AI Agent"),
    ("topic:autogen", "AI Agent"),
    ("topic:ai-sdk", "AI Tools"),
    ("topic:ai-infrastructure", "LLM Infra"),
    ("topic:ai-workflow", "Automation"),
    ("topic:ai-orchestration", "AI Agent"),
    ("topic:prompt-library", "Prompt"),
    ("topic:llm-security", "Safety"),
    ("topic:ai-gateway", "LLM Infra"),
    ("topic:knowledge-graph", "RAG"),
    ("topic:data-agent", "Data"),
    ("topic:text2sql", "Data"),
    ("topic:ai-search", "RAG"),
    ("topic:document-ai", "Data"),
    ("topic:voice-ai", "Speech"),
    ("topic:ai-voice", "Speech"),
    ("topic:llm-agent", "AI Agent"),
    ("topic:agent-tools", "AI Tools"),
    ("topic:agent-memory-system", "Memory"),
    ("topic:ai-employee", "AI Agent"),
    ("topic:agent-based-model", "AI Agent"),
    ("topic:ai-automation", "Automation"),
    ("topic:agent-sdk", "AI Agent"),
    ("topic:ai-agents-framework", "AI Agent"),
    ("topic:mcp-tools", "MCP"),
    ("topic:ai-engineering", "LLM Infra"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", type=int, default=520)
    args = ap.parse_args()

    data = json.load(open(m.CACHE, encoding="utf-8"))
    chosen = data["chosen"]
    have = {(r.get("repo") or "").lower() for r in chosen}
    known, _queue = m.queue_keys()
    print("chosen now: %d | need: %d" % (len(chosen), max(0, args.target - len(chosen))))

    cands = {}
    for query, category in QUERIES:
        if len(chosen) + len(cands) >= args.target:
            break
        for page in (1, 2):
            params = {"q": "%s stars:>=100" % query, "sort": "stars",
                      "order": "desc", "per_page": "100", "page": str(page)}
            status, res = m.api_get("/search/repositories", params)
            if status in (403, 429):
                time.sleep(20)
                status, res = m.api_get("/search/repositories", params)
            if status != 200 or not isinstance(res, dict):
                print("  query failed (%s): %s" % (status, query), flush=True)
                break
            items = res.get("items") or []
            for r in items:
                fn = (r.get("full_name") or "").lower()
                if not fn or "/" not in fn or fn in known or fn in have or fn in cands:
                    continue
                if r.get("fork") or r.get("archived") or (r.get("size") or 0) < 20:
                    continue
                row = {
                    "repo": r.get("full_name"),
                    "name": r.get("name") or fn.split("/")[-1],
                    "desc": m.clean(r.get("description") or ""),
                    "category": category,
                    "stars": r.get("stargazers_count") or 0,
                    "query": query,
                    "license": ((r.get("license") or {}) or {}).get("spdx_id"),
                    "license_name": ((r.get("license") or {}) or {}).get("name"),
                    "archived": bool(r.get("archived")),
                }
                if not m.is_relevant(row):
                    continue
                cands[fn] = row
            if len(items) < 100:
                break
            time.sleep(2.2)
        print("  %-38s pool %d / need %d" % (query, len(chosen) + len(cands),
                                             args.target), flush=True)
        time.sleep(1.6)

    ordered = sorted(cands.values(), key=lambda r: r["stars"], reverse=True)
    added = 0
    for row in ordered:
        if len(chosen) >= args.target:
            break
        status, res = m.api_get("/repos/" + row["repo"])
        if status in (403, 429):
            time.sleep(20)
            status, res = m.api_get("/repos/" + row["repo"])
        if status != 200 or not isinstance(res, dict):
            continue
        lic = (res.get("license") or {}) or {}
        row["license"] = lic.get("spdx_id") if lic.get("spdx_id") not in (None, "", "NOASSERTION") else None
        row["license_name"] = lic.get("name")
        row["archived"] = bool(res.get("archived"))
        row["stars"] = res.get("stargazers_count") or row["stars"]
        row["verified"] = True
        chosen.append(row)
        added += 1
        time.sleep(0.12)

    data["chosen"] = chosen
    data["supplemented"] = added
    tmp = m.CACHE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp, m.CACHE)

    with open(m.CSV_PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# User repo batch round 2 2026-12-09 (strong AI agent / MCP / RAG / "
                 "inference / automation upstreams, discovered + API-verified)\n")
        for num, row in enumerate(chosen, 1):
            fh.write("%d,%s,https://github.com/%s,%s,%s\n" % (
                num, row["name"], row["repo"], row["desc"] or row["category"], row["category"]))
    print("supplemented: %d | chosen now: %d" % (added, len(chosen)))
    print("rewrote cache + csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

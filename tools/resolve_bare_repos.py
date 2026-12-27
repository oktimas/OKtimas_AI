# File: tools/resolve_bare_repos.py
# -*- coding: utf-8 -*-
"""Resolve 799 bare-name repo entries to owner/repo via GitHub search API.

Rule: pick the highest-stars exact-name match; if the top hit's name differs
in case only from the entry, accept it directly. Otherwise require exact
case-insensitive name equality among results and take max-stars.
Unresolved entries are marked 'unresolved' with reason; nothing deleted.
Rate-limit aware: sleep 2.2s between calls (60/hr unauthenticated is too
tight for 799, so we batch many names per search query via OR).
"""
import json, sys, time, urllib.parse, urllib.request
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
REG = "data/deep_integration_registry.json"
UA = {"User-Agent": "oktimas-registry-heal"}


def search(query: str, per_page: int = 50):
    url = ("https://api.github.com/search/repositories?q="
           + urllib.parse.quote(query) + f"&per_page={per_page}")
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            time.sleep(5 + attempt * 10)
    return None


def main() -> None:
    reg = json.load(open(REG, encoding="utf-8"))
    items = reg["items"]
    todo = [it for it in items
            if "/" not in it["repo"] and not it["repo"].endswith("(org)")]
    print("to resolve:", len(todo))
    by_name = defaultdict(list)
    for it in todo:
        by_name[it["repo"].lower()].append(it)
    names = sorted(by_name)
    resolved = unresolved = 0
    batch = []
    for name in names:
        batch.append(f'"{name}" in:name')
        if len(batch) < 5 and name is not names[-1]:
            continue
        res = search(" OR ".join(f'"{b}"' for b in batch) if len(batch) > 1 else batch[0])
        batch = []
        time.sleep(2.2)
        if not res or not res.get("items"):
            unresolved += len(by_name[name]) if res is None else 0
            continue
        hits = res["items"]
        exact = [h for h in hits
                 if h["name"].lower() == name or h["name"] == name]
        if not exact:
            for it in by_name[name]:
                it["status"] = "unresolved"
                it["unresolved_reason"] = "no exact name match"
            unresolved += len(by_name[name])
            continue
        best = max(exact, key=lambda h: h["stargazers_count"])
        for it in by_name[name]:
            it["repo"] = best["full_name"]
            it["resolved_stars"] = best["stargazers_count"]
            it["healed"] = "github-search"
            resolved += 1
    json.dump(reg, open(REG, "w", encoding="utf-8"), indent=1)
    left = [it for it in items
            if "/" not in it["repo"] and not it["repo"].endswith("(org)")]
    print("resolved:", resolved, "| unresolved:", unresolved)
    print("bare-name rows left:", len(left))
    print("RESULT:", "RESOLVE-OK" if not left else "RESOLVE-PARTIAL")


if __name__ == "__main__":
    main()

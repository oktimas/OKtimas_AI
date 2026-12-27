# File: tools/resolve_bare_repos2.py
# -*- coding: utf-8 -*-
"""Single-name-at-a-time GitHub resolver for the remaining 661 bare names.

Safer than the batch-OR approach: one query per unique name, sleeps 2.5s,
retries with backoff, and writes progress after every 25 names so a crash
never loses work. Accepts the highest-stars exact (case-insensitive) name
match; marks failures 'unresolved' without deleting anything.
"""
import json, sys, time, urllib.parse, urllib.request
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
REG = "data/deep_integration_registry.json"
UA = {"User-Agent": "oktimas-registry-heal"}


def search(name: str):
    url = ("https://api.github.com/search/repositories?q="
           + urllib.parse.quote(f'"{name}" in:name') + "&per_page=20")
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except Exception:  # noqa: BLE001
            time.sleep(6 + attempt * 12)
    return None


def main() -> None:
    reg = json.load(open(REG, encoding="utf-8"))
    items = reg["items"]
    by_name = defaultdict(list)
    for it in items:
        r = it["repo"]
        if "/" not in r and not r.endswith("(org)"):
            by_name[r.lower()].append(it)
    names = sorted(by_name)
    print("unique names:", len(names))
    done = fails = 0
    for i, name in enumerate(names, 1):
        res = search(name)
        time.sleep(2.5)
        if res is None:
            for it in by_name[name]:
                it["status"] = "unresolved"
                it["unresolved_reason"] = "search-failed"
            fails += len(by_name[name])
            continue
        hits = res.get("items") or []
        exact = [h for h in hits if h["name"].lower() == name]
        if not exact:
            for it in by_name[name]:
                it["status"] = "unresolved"
                it["unresolved_reason"] = "no-exact-match"
            fails += len(by_name[name])
        else:
            best = max(exact, key=lambda h: h["stargazers_count"])
            for it in by_name[name]:
                it["repo"] = best["full_name"]
                it["resolved_stars"] = best["stargazers_count"]
                it["healed"] = "github-search-single"
                it.pop("status", None)
                it.pop("unresolved_reason", None)
                done += 1
        if i % 25 == 0:
            json.dump(reg, open(REG, "w", encoding="utf-8"), indent=1)
            print(f"progress {i}/{len(names)} done={done} fails={fails}", flush=True)
    json.dump(reg, open(REG, "w", encoding="utf-8"), indent=1)
    left = [it for it in items
            if "/" not in it["repo"] and not it["repo"].endswith("(org)")]
    print("resolved:", done, "| failed:", fails)
    print("bare rows left:", len(left))
    print("RESULT:", "RESOLVE-OK" if not left else "RESOLVE-PARTIAL")


if __name__ == "__main__":
    main()

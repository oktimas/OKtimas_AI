# -*- coding: utf-8 -*-
"""Galaxy audit — 890 list me se kaunsi repo PEHLE SE OKTIMAS me hai?

Method (fast, evidence-based):
  1. Poore integration surface (brain/, tools/, root *_integration.py, api/,
     integrations/) se ek URL index banata hai: har file me jo bhi URL likha
     hai wo normalize ho ke index me aa jata hai.
  2. Har manifest entry ka canonical owner/repo (ya domain+path) us index me
     dhoonda jata hai — match = pehle se integrated (proof: file path).
  3. Skip / org / builtin entries alag buckets me (unko integrate nahi karna).

Output: data/galaxy/audit.json  (+ console summary)
Usage:
    python -m scripts.galaxy.audit            # scan + report
    python -m scripts.galaxy.audit --fast     # cached index use karo
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections import defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

INDEX_CACHE = os.path.join(BASE, "data", "galaxy", "url_index.json")
AUDIT_OUT = os.path.join(BASE, "data", "galaxy", "audit.json")

SCAN_DIRS = ["brain", "tools", "api", "integrations", "scripts"]
URL_RE = re.compile(r"https?://[^\s\"'`<>)\]|,;]+")


def _rg_urls(paths: list[str]) -> list[str]:
    """rg se saare URLs (file ke saath) nikaalo — ek hi pass."""
    exe = "rg"
    args = [exe, "-o", "-H", "--no-line-number", "--no-messages",
            "--encoding", "utf-8", "-g", "*.py", "-g", "!scripts/galaxy/**",
            r"https?://[^\s\"'`<>)\]|,;]+"] + paths
    try:
        proc = subprocess.run(args, cwd=BASE, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=1800)
    except FileNotFoundError:
        return []
    return (proc.stdout or "").splitlines()


def build_index() -> dict:
    existing = [d for d in SCAN_DIRS if os.path.isdir(os.path.join(BASE, d))]
    lines = _rg_urls(existing)
    # root-level empire_*_integration.py bhi
    roots = [f for f in os.listdir(BASE)
             if f.endswith("_integration.py") or f.endswith("_layer.py")]
    if roots:
        lines += _rg_urls(roots)
    index: dict[str, list[str]] = defaultdict(list)
    for line in lines:
        # format: <path>:<url>
        if ":" not in line:
            continue
        path, _, url = line.partition(":")
        if not url.startswith("http"):
            continue
        norm = url.strip().rstrip(".").lower()
        key = _url_key(norm)
        if key and path not in index[key]:
            index[key].append(path)
    return {k: v[:8] for k, v in index.items()}


def _url_key(url: str) -> str:
    """URL ko owner/repo (ya domain/path) key me badlo."""
    m = re.search(r"(?:github|gitlab)\.(?:com|org|io)/([a-z0-9_.-]+)/([a-z0-9_.-]+)", url)
    if m:
        owner, repo = m.group(1), m.group(2)
        if repo.endswith(".git"):
            repo = repo[:-4]
        return f"{owner}/{repo}"
    m = re.search(r"https?://([a-z0-9.-]+)(/[^\s?#]*)?", url)
    if not m:
        return ""
    host, path = m.group(1), (m.group(2) or "").strip("/")
    return f"{host}/{path.split('/')[0]}" if path else host


def load_index(fast: bool) -> dict:
    if fast and os.path.isfile(INDEX_CACHE):
        with open(INDEX_CACHE, encoding="utf-8") as fh:
            return json.load(fh)
    idx = build_index()
    os.makedirs(os.path.dirname(INDEX_CACHE), exist_ok=True)
    with open(INDEX_CACHE, "w", encoding="utf-8") as fh:
        json.dump(idx, fh, ensure_ascii=False)
    return idx


def _candidate_keys(entry: dict) -> list[str]:
    keys: list[str] = []
    owner, repo = entry.get("owner") or "", entry.get("repo") or ""
    if owner and repo:
        keys.append(f"{owner.lower()}/{repo.lower()}")
    url = (entry.get("url") or "").lower()
    m = re.search(r"https?://([a-z0-9.-]+)(/[^\s?#]*)?", url)
    if m:
        host, path = m.group(1), (m.group(2) or "").strip("/")
        if path:
            keys.append(f"{host}/{path.split('/')[0].lower()}")
        else:
            keys.append(host)
    return keys


def audit(rows: list[dict], index: dict) -> dict:
    buckets = {"covered": [], "new": [], "skip": [], "org": [], "builtin": []}
    for r in rows:
        if r["kind"] != "repo":
            buckets[r["kind"]].append(r)
            continue
        hits: list[str] = []
        for key in _candidate_keys(r):
            hits.extend(index.get(key, []))
        hits = sorted(set(hits))
        row = dict(r)
        row["evidence"] = hits[:6]
        (buckets["covered"] if hits else buckets["new"]).append(row)
    return buckets


def main(argv: list[str]) -> int:
    from scripts.galaxy import manifest as mf

    fast = "--fast" in argv
    rows = mf.load_entries()
    index = load_index(fast)
    buckets = audit(rows, index)
    report = {
        "generated_utc": "2026-12-10",
        "index_keys": len(index),
        "summary": {k: len(v) for k, v in buckets.items()},
        "covered": [{"id": b["id"], "name": b["name"], "evidence": b["evidence"]}
                    for b in buckets["covered"]],
        "new": [{"id": b["id"], "name": b["name"], "url": b["url"],
                 "slug": b["slug"], "category": b["category"], "note": b["note"]}
                for b in buckets["new"]],
    }
    os.makedirs(os.path.dirname(AUDIT_OUT), exist_ok=True)
    with open(AUDIT_OUT, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    print(f"url index keys   : {len(index)}")
    for k in ("covered", "new", "skip", "org", "builtin"):
        print(f"  {k:<8}: {len(buckets[k])}")
    print(f"repo entries     : {len(buckets['covered']) + len(buckets['new'])}")
    if buckets["new"]:
        print("\nNEW (integrate karna hai) — pehle 30:")
        for b in buckets["new"][:30]:
            print(f"  #{b['id']:<4} {b['name']:<24} {b['category']:<22} {b['url']}")
    print("\nwrote", AUDIT_OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

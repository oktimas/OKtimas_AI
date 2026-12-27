#!/usr/bin/env python3
"""Strict alias pass for batch 650gk: resolve a 404 row inside its OWNER catalog.

Context (measured, not assumed): the list's invented slugs are usually
`owner/<name>-hub` while the real repo is `owner/<name>`.  A plain GitHub
repository *search* is unsafe here — it happily returns a random user's fork of
the project whose repo name happens to contain every label word (first pass
produced `abhay123-hub/rasa-calm-demo` for "Rasa Demo Hub").  Those are dropped.

This pass only trusts the owner the user wrote:

    1. fetch `/users/<owner>/repos` (one call per owner)
    2. keep a candidate only if its name tokens are a subset of the LABEL tokens
       (at most one extra token is tolerated, e.g. "Ingress Hub" -> ingress-nginx)
    3. at least one *distinctive* token must match (label tokens minus owner
       tokens), otherwise the row stays `none`
    4. best (distinctive coverage, stars) wins; every accepted slug comes from
       that owner's live catalog, so it exists by construction

Run: python scripts/lesson_650gk_owner_aliases.py [--dry-run] [--keep-search]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
BATCH = "650gk"
API = "https://api.github.com"
STOP = {"hub", "the", "of", "and", "for", "demo", "demos", "examples", "samples",
        "templates", "docs", "official", "list", "awesome", "starter", "starters",
        "kit", "sdk", "plugin", "plugins", "extension", "extensions", "repo",
        "github", "api", "app", "apps", "tool", "tools", "core", "cli", "base",
        "platform", "server", "client", "library", "lib", "framework"}


def token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = token()
HEADERS = {"Accept": "application/vnd.github+json", "User-Agent": "oktimas-repo-sync",
           **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})}


def get(url: str):
    req = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            if exc.code in (403, 429):
                time.sleep(10 * (attempt + 1))
                continue
            return None
        except Exception:  # noqa: BLE001
            time.sleep(2 * (attempt + 1))
    return None


def toks(text: str) -> set[str]:
    return set(re.sub(r"[^a-z0-9 ]+", " ", text.lower()).split()) - STOP


def owner_repos(owner: str) -> list[dict]:
    out: list[dict] = []
    for page in (1, 2):
        data = get(f"{API}/users/{owner}/repos?per_page=100&page={page}&sort=updated")
        if not isinstance(data, list) or not data:
            break
        out.extend(data)
        if len(data) < 100:
            break
    return out


def match(label: str, owner: str, repos: list[dict]):
    """Best (slug, coverage, stars) candidate inside this owner's catalog."""
    lab = toks(label)
    own = toks(owner)
    distinctive = lab - own
    if not distinctive:
        return None
    best = None
    for repo in repos:
        name = str(repo.get("name") or "")
        cand = toks(name)
        if not cand:
            continue
        extra = cand - lab
        if len(extra) > 1:            # tolerate one extra word (ingress-nginx)
            continue
        shared = cand & distinctive
        if not shared:
            continue
        coverage = len(shared) / len(distinctive)
        stars = int(repo.get("stargazers_count") or 0)
        key = (coverage, stars)
        if best is None or key > best[0]:
            best = (key, str(repo.get("full_name") or ""), coverage, stars)
    if best is None:
        return None
    _, slug, coverage, stars = best
    return slug, coverage, stars


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--keep-search", action="store_true",
                    help="keep the (untrusted) label-search aliases from pass 1")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    alias_file = DATA / f"empire_batch_{BATCH}_aliases.json"
    labels = json.loads((DATA / f"empire_batch_{BATCH}_labels.json").read_text(encoding="utf-8"))
    payload = json.loads(alias_file.read_text(encoding="utf-8"))
    rows = payload["rows"]

    dropped_search = 0
    if not args.keep_search:
        for k, v in rows.items():
            if v.get("how") == "search":
                rows[k] = {"slug": "", "how": "none", "listed": v.get("listed", ""),
                           "evidence": "label-search alias dropped (not canonical)"}
                dropped_search += 1
    print(f"search aliases dropped: {dropped_search}")

    todo = [k for k, v in rows.items() if v.get("how") == "none" and "/" in str(v.get("listed", ""))]
    by_owner: dict[str, list[str]] = defaultdict(list)
    for k in todo:
        by_owner[rows[k]["listed"].partition("/")[0].lower()].append(k)
    print(f"unresolved rows: {len(todo)} across {len(by_owner)} owners")

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        catalogs = dict(zip(by_owner, pool.map(owner_repos, list(by_owner))))
    non_empty = sum(1 for v in catalogs.values() if v)
    print(f"owner catalogs with repos: {non_empty}/{len(catalogs)}")

    resolved = 0
    for owner, keys in by_owner.items():
        repos = catalogs.get(owner) or []
        if not repos:
            continue
        for k in keys:
            hit = match(labels.get(k, ""), owner, repos)
            if not hit:
                continue
            slug, coverage, stars = hit
            rows[k] = {
                "slug": slug, "how": "owner", "listed": rows[k]["listed"],
                "evidence": f"owner catalog '{owner}', coverage={coverage:.2f}, stars={stars}",
            }
            resolved += 1

    counts: dict[str, int] = {}
    for v in rows.values():
        counts[v["how"]] = counts.get(v["how"], 0) + 1
    print(f"owner-resolved: {resolved} | counts {counts}")

    if args.dry_run:
        for k in sorted(rows, key=int)[:20]:
            if rows[k]["how"] == "owner":
                print("  ", k, rows[k]["listed"], "->", rows[k]["slug"])
        print("dry-run: nothing written")
        return 0

    payload["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload["counts"] = counts
    payload["note"] = ("direct/renamed = api.github.com; owner = owner catalog token match; "
                       "nothing guessed")
    alias_file.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    spec = json.loads((DATA / "empire_specs.json").read_text(encoding="utf-8"))
    known = {str(r.get("slug", "")).lower() for r in spec if isinstance(r, dict)}
    resolved_rows = {k: v for k, v in rows.items() if v["slug"]}
    st = {
        "generated_at": payload["generated_at"],
        "batch": BATCH,
        "rows_total": len(rows),
        "resolved": len(resolved_rows),
        "already_in_manifest": sum(1 for v in resolved_rows.values() if v["slug"].lower() in known),
        "new_rows": sum(1 for v in resolved_rows.values() if v["slug"].lower() not in known),
        "unique_repos": len({v["slug"].lower() for v in resolved_rows.values()}),
        "unresolved": len(rows) - len(resolved_rows),
        "by_how": counts,
    }
    (DATA / f"empire_batch_{BATCH}_status.json").write_text(
        json.dumps(st, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"status: {st}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

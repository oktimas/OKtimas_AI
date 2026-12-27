#!/usr/bin/env python3
"""Resolve 404 slugs from Hassan's tenth list (650e) to real, verified repos.

Two evidence-only passes, no guessing:

  A. deterministic stems — strip the demo/example suffix from the slug and ask
     GitHub for `owner/stem` (and `owner/owner` for bare `owner/demo` rows).
  B. GitHub search — `q=<term> in:name`, accept only an exact/prefix name match
     with a star floor, preferring the same owner.

Anything not proven stays `none` and is reported, never invented.

    python scripts/resolve_lesson_650e_aliases.py [--workers 8] [--search]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650e_url_check.json"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_650e_aliases.json"
API = "https://api.github.com/repos/"
SEARCH = "https://api.github.com/search/repositories"


def _token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = _token()
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "oktimas-repo-sync",
    **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
}
_LOCK = threading.Lock()
_SEARCH_LOCK = threading.Lock()
_LAST_SEARCH = {"t": 0.0}
_SEARCHES = {"n": 0}

SUFFIXES = (
    "demo", "demos", "examples", "example", "samples", "sample", "gallery",
    "site", "custom", "commerce", "dashboard", "dashboards", "blog", "api",
    "shop", "store", "models", "model", "config", "policies", "rules", "flows",
    "apps", "app", "bots", "tests", "mocks", "snapshots", "templates", "lists",
    "feeds", "plugins", "extensions", "challenges", "solutions", "lessons",
    "queries", "artifacts", "scans", "profiles", "signatures", "detections",
    "navigator", "abilities", "workflows", "workers", "functions", "services",
    "jobs", "sources", "pieces", "nodes", "scripts", "pipelines", "agents",
    "movies", "taxi", "nyc", "tpc", "iot", "search", "auth", "branching",
    "todos", "migrations", "mount", "acl", "mesh", "routing", "zones",
    "filters", "sensors", "converters", "automations", "quickstart",
    "tutorial", "docs", "playground", "starter", "showcase", "cookbook",
    "jmap", "sms", "voice", "calls", "verify", "inbox", "topics", "budget",
    "finance", "portfolio", "ledger", "invoices", "clients", "mobile",
    "catalog", "billing", "usage", "router", "pos", "manufacturing",
    "modules", "crm", "pharma", "people", "tickets", "booking", "polls",
    "events", "campaigns", "segments", "contacts", "mail", "chat", "bots",
    "mortgage", "botkit", "instances", "wpp", "dialplan", "pjsip", "opensips",
    "b2bua", "xml", "react", "loops", "grid", "load", "plans", "design",
    "storage", "workers", "edge", "hasura", "postgraphile", "remix",
    "drizzle", "kysely", "liquibase", "alembic", "console", "headscale",
    "netbird", "pritunl", "algo", "outline", "singbox", "shadowsocks",
    "unbound", "pdns", "go2rtc", "mediamtx", "videoroom", "broadcaster",
)

GENERIC = {
    "demo", "demos", "example", "examples", "sample", "samples", "gallery",
    "site", "custom", "docs", "playground", "starter", "showcase",
}


def _get(slug: str, timeout: int = 25) -> dict:
    req = urllib.request.Request(API + slug, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            d = json.load(resp)
        return {
            "status": "ok",
            "full_name": d.get("full_name") or slug,
            "license": (d.get("license") or {}).get("spdx_id") or "NOASSERTION",
            "size_kb": int(d.get("size") or 0),
            "stars": int(d.get("stargazers_count") or 0),
            "archived": bool(d.get("archived")),
            "language": d.get("language") or "",
            "description": (d.get("description") or "")[:300],
        }
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"status": "not-found"}
        if exc.code in (403, 429):
            time.sleep(20)
            return _get(slug, timeout)
        return {"status": "error", "http": exc.code}
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc)[:160]}


def _search(term: str, owner: str = "") -> list:
    """One search call, throttled to stay under 30/min."""
    with _SEARCH_LOCK:
        wait = 2.1 - (time.time() - _LAST_SEARCH["t"])
        if wait > 0:
            time.sleep(wait)
        _LAST_SEARCH["t"] = time.time()
        _SEARCHES["n"] += 1
    q = "%s in:name" % term
    if owner:
        q += " user:%s" % owner
    url = SEARCH + "?" + urllib.parse.urlencode(
        {"q": q, "sort": "stars", "order": "desc", "per_page": 5}
    )
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            d = json.load(resp)
        return d.get("items", [])
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 429):
            time.sleep(25)
            return _search(term, owner)
        return []
    except Exception:  # noqa: BLE001
        return []


def candidates(slug: str) -> list:
    owner, _, name = slug.partition("/")
    out: list = []
    low = name.lower()

    # A1: demo-<x> -> <x>
    if low.startswith("demo-") and len(name) > 5:
        out.append("%s/%s" % (owner, name[5:]))
    # A2: <x>-<suffix> -> <x>  (only known suffixes, keep the longest stem)
    parts = low.split("-")
    if len(parts) >= 2 and parts[-1] in SUFFIXES:
        stem = name[: -(len(parts[-1]) + 1)]
        if stem and stem.lower() not in GENERIC:
            out.append("%s/%s" % (owner, stem))
    # A3: <x>-<generic> -> <x> for any single trailing token
    if len(parts) >= 2 and parts[-1] in GENERIC:
        out.append("%s/%s" % (owner, name[: -(len(parts[-1]) + 1)]))
    # A4: bare owner/demo -> owner/owner
    if low in GENERIC:
        out.append("%s/%s" % (owner, owner))
    # A5: owner/x-demo-extra -> owner/x
    if "-" in low:
        out.append("%s/%s" % (owner, low.split("-")[0]))
    seen, uniq = set(), []
    for c in out:
        c = c.strip("/")
        if c and c.lower() not in seen and c.lower() != slug.lower():
            seen.add(c.lower())
            uniq.append(c)
    return uniq


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--search", action="store_true", help="run pass B (search)")
    args = ap.parse_args()

    payload = json.loads(CHECK_FILE.read_text(encoding="utf-8"))
    rows = payload["rows"]
    todo = {k: v for k, v in rows.items() if v.get("status") != "ok"}

    # ---- pass A: deterministic stems, deduped verification
    plan = {k: candidates(v["slug"]) for k, v in todo.items()}
    unique = sorted({c for cs in plan.values() for c in cs})
    print("pass A: %d unresolved rows · %d unique candidates" % (len(todo), len(unique)))

    verified: dict[str, dict] = {}
    done = {"n": 0}

    def check(slug):
        verified[slug.lower()] = _get(slug)
        with _LOCK:
            done["n"] += 1
            if done["n"] % 100 == 0:
                print("  verified %d/%d" % (done["n"], len(unique)), flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(check, unique))

    resolved = {}
    for num, slug in ((k, v["slug"]) for k, v in todo.items()):
        hit = None
        for cand in plan[num]:
            info = verified.get(cand.lower()) or {}
            if info.get("status") == "ok":
                hit = (cand, info)
                break
        if hit:
            resolved[num] = {"status": "alias", "slug": slug, "full_name": hit[1]["full_name"],
                             "candidate": hit[0], "license": hit[1]["license"],
                             "stars": hit[1]["stars"], "size_kb": hit[1]["size_kb"],
                             "archived": hit[1]["archived"], "language": hit[1]["language"],
                             "description": hit[1]["description"], "method": "stem"}
    print("pass A resolved %d" % len(resolved))

    # ---- pass B: search
    if args.search:
        left = {k: v for k, v in todo.items() if k not in resolved}
        print("pass B: searching %d rows" % len(left))

        def find(item):
            num, row = item
            owner = row["slug"].split("/")[0]
            name = row["slug"].split("/", 1)[1]
            terms = [t for t in name.replace("_", "-").split("-") if t and t not in GENERIC]
            term = "-".join(terms) if terms else name
            best = None
            for cand_owner in (owner, ""):
                items = _search(term, cand_owner)
                for it in items:
                    full = it.get("full_name", "")
                    rname = full.split("/")[-1].lower()
                    stars = int(it.get("stargazers_count") or 0)
                    same_owner = full.split("/")[0].lower() == owner.lower()
                    exact = rname == term.lower()
                    prefix = rname.startswith(term.lower()) and len(term) >= 4
                    if not (exact or prefix):
                        continue
                    if stars < 30 and not same_owner:
                        continue
                    score = (100 if exact else 60) + (40 if same_owner else 0) + min(stars, 20000) / 1000.0
                    if best is None or score > best[0]:
                        best = (score, it)
                if best:
                    break
            if best:
                it = best[1]
                return num, {
                    "status": "alias", "slug": row["slug"],
                    "full_name": it["full_name"],
                    "candidate": it["full_name"],
                    "license": (it.get("license") or {}).get("spdx_id") or "NOASSERTION",
                    "stars": int(it.get("stargazers_count") or 0),
                    "size_kb": int(it.get("size") or 0),
                    "archived": bool(it.get("archived")),
                    "language": it.get("language") or "",
                    "description": (it.get("description") or "")[:300],
                    "method": "search",
                }
            return num, {"status": "none", "slug": row["slug"], "method": "search"}

        with ThreadPoolExecutor(max_workers=1) as pool:
            for num, res in pool.map(find, list(left.items())):
                resolved[num] = res
                if len(resolved) % 25 == 0:
                    print("  %d resolved so far (searches %d)" % (len(resolved), _SEARCHES["n"]), flush=True)
        print("pass B searches used: %d" % _SEARCHES["n"])

    for num, row in todo.items():
        resolved.setdefault(num, {"status": "none", "slug": row["slug"], "method": "stem"})

    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_file": "brain/data/empire_user_list_650e.txt",
        "counts": {
            "alias": sum(1 for v in resolved.values() if v["status"] == "alias"),
            "none": sum(1 for v in resolved.values() if v["status"] == "none"),
        },
        "rows": resolved,
    }
    OUT_FILE.write_text(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    print("aliases %d · no-upstream %d · written %s" % (out["counts"]["alias"], out["counts"]["none"], OUT_FILE.name))
    return 0


if __name__ == "__main__":
    sys.exit(main())

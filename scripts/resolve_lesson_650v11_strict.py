#!/usr/bin/env python3
"""STRICT alias resolution for Hassan's eleventh list (650v11).

The first resolver pass used a loose global name search; it produced aliases
that were clearly unrelated (e.g. `mudler/backends` -> a school project).  This
script refuses that.  Only two kinds of evidence are accepted:

  A. deterministic stems — the owner itself has the guessed repo:
       owner/lab-x        -> owner/x
       owner/x-demo       -> owner/x        (known suffix table)
       owner/lab          -> owner/owner
       owner/a-b-c        -> owner/a, owner/a-b   (package in a monorepo)
  B. same-owner search — the listed owner owns a repo whose name exactly
     matches (or starts with) the row's meaningful term, stars >= 30.
  C. global search — accepted ONLY for an exact name match with stars >= 3000
     and term length >= 6; recorded as `search-global` so it can be audited.

Everything else stays `none` with the reason.  No unrelated repo is invented.

    python scripts/resolve_lesson_650v11_strict.py --workers 8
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

CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650v11_url_check.json"
OLD_FILE = ROOT / "brain" / "data" / "empire_batch_650v11_aliases.json"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_650v11_aliases_strict.json"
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
_LAST = {"t": 0.0}
_SEARCHES = {"n": 0}

# suffixes that are safe to strip for THIS list (templated `lab-*` names)
SUFFIXES = {
    "demo", "demos", "examples", "example", "samples", "sample", "gallery",
    "site", "custom", "commerce", "dashboard", "dashboards", "blog", "api",
    "shop", "store", "models", "model", "config", "configs", "policies",
    "rules", "flows", "apps", "app", "bots", "tests", "mocks", "snapshots",
    "templates", "lists", "feeds", "plugins", "extensions", "challenges",
    "solutions", "lessons", "queries", "artifacts", "scans", "profiles",
    "signatures", "detections", "navigator", "abilities", "workflows",
    "workers", "functions", "services", "jobs", "sources", "pieces", "nodes",
    "scripts", "pipelines", "agents", "movies", "taxi", "nyc", "tpc", "iot",
    "search", "auth", "branching", "todos", "migrations", "mount", "acl",
    "mesh", "routing", "zones", "filters", "sensors", "converters",
    "automations", "quickstart", "tutorial", "docs", "playground", "starter",
    "showcase", "cookbook", "inbox", "topics", "budget", "finance",
    "portfolio", "ledger", "invoices", "clients", "mobile", "catalog",
    "billing", "usage", "router", "pos", "manufacturing", "modules", "crm",
    "people", "tickets", "booking", "polls", "events", "campaigns",
    "segments", "contacts", "mail", "chat", "instances", "dialplan", "pjsip",
    "opensips", "b2bua", "xml", "react", "loops", "grid", "load", "plans",
    "design", "storage", "edge", "hasura", "postgraphile", "remix", "drizzle",
    "kysely", "liquibase", "alembic", "console", "headscale", "netbird",
    "pritunl", "algo", "outline", "singbox", "shadowsocks", "unbound", "pdns",
    "go2rtc", "mediamtx", "videoroom", "broadcaster", "macros", "addons",
    "shaders", "assets", "components", "fiber", "loaders", "engine", "cts",
    "default", "bluetooth", "quirks", "cores", "effects", "platforms",
    "pico", "appstore", "widgets", "monitors", "collectors", "remap", "bit",
    "sdk", "js", "tracker", "theme", "themes", "importer", "storefront",
    "frontends", "fhir", "viewer", "bundle", "exploration", "content",
    "course", "plugin", "nbgrader", "tracks", "decks", "packages",
    "deployments", "forms", "metadata", "adaptors", "prompts", "animations",
    "worlds", "menagerie", "datasets", "meet", "kiosk", "testdata", "photos",
    "scraper", "roms", "wiki", "extractor", "builds", "onion", "convert",
    "workstation", "notebooks", "notebook", "papers", "books", "curriculum",
    "interview", "hub", "labs", "lab",
}

GENERIC = {"demo", "demos", "example", "examples", "sample", "samples",
           "gallery", "site", "custom", "docs", "playground", "starter",
           "showcase", "lab"}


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
    with _SEARCH_LOCK:
        wait = 2.1 - (time.time() - _LAST["t"])
        if wait > 0:
            time.sleep(wait)
        _LAST["t"] = time.time()
        _SEARCHES["n"] += 1
    q = "%s in:name" % term
    if owner:
        q += " user:%s" % owner
    url = SEARCH + "?" + urllib.parse.urlencode(
        {"q": q, "sort": "stars", "order": "desc", "per_page": 6})
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp).get("items", [])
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
    parts = low.split("-")
    if low.startswith("lab-") and len(name) > 4:
        out.append("%s/%s" % (owner, name[4:]))
        stem2 = name[4:]
        p2 = stem2.lower().split("-")
        if len(p2) >= 2 and p2[-1] in SUFFIXES:
            out.append("%s/%s" % (owner, stem2[: -(len(p2[-1]) + 1)]))
    if low.startswith("demo-") and len(name) > 5:
        out.append("%s/%s" % (owner, name[5:]))
    if len(parts) >= 2 and parts[-1] in SUFFIXES:
        stem = name[: -(len(parts[-1]) + 1)]
        if stem and stem.lower() not in GENERIC:
            out.append("%s/%s" % (owner, stem))
    if len(parts) >= 2 and parts[-1] in GENERIC:
        out.append("%s/%s" % (owner, name[: -(len(parts[-1]) + 1)]))
    if low in GENERIC or low == "lab":
        out.append("%s/%s" % (owner, owner))
    if len(parts) >= 3:
        out.append("%s/%s" % (owner, "-".join(parts[:2])))
        out.append("%s/%s" % (owner, parts[0]))
    seen, uniq = set(), []
    for c in out:
        c = c.strip("/")
        if c and c.lower() not in seen and c.lower() != slug.lower() and " " not in c:
            seen.add(c.lower())
            uniq.append(c)
    return uniq


def _entry(row: dict, info: dict, method: str, candidate: str) -> dict:
    return {
        "status": "alias", "slug": row["slug"], "full_name": info["full_name"],
        "candidate": candidate, "license": info["license"],
        "stars": info["stars"], "size_kb": info["size_kb"],
        "archived": info["archived"], "language": info["language"],
        "description": info["description"], "method": method,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--no-search", action="store_true")
    args = ap.parse_args()

    payload = json.loads(CHECK_FILE.read_text(encoding="utf-8"))
    rows = payload["rows"]
    todo = {k: v for k, v in rows.items() if v.get("status") != "ok"}

    plan = {k: candidates(v["slug"]) for k, v in todo.items()}
    unique = sorted({c for cs in plan.values() for c in cs})
    print("pass A: %d rows · %d unique deterministic candidates" % (len(todo), len(unique)))
    verified: dict[str, dict] = {}
    done = {"n": 0}

    def check(cand):
        info = _get(cand)
        with _LOCK:
            verified[cand.lower()] = info
            done["n"] += 1
            if done["n"] % 200 == 0:
                print("  verified %d/%d" % (done["n"], len(unique)), flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(check, unique))

    resolved: dict = {}
    for num, row in todo.items():
        for cand in plan[num]:
            info = verified.get(cand.lower()) or {}
            if info.get("status") == "ok":
                resolved[num] = _entry(row, info, "stem", cand)
                break
    print("pass A resolved %d" % len(resolved))

    if not args.no_search:
        rest = {k: v for k, v in todo.items() if k not in resolved}
        print("pass B (same-owner only): %d rows" % len(rest))

        def find(item):
            num, row = item
            owner, _, name = row["slug"].partition("/")
            terms = [t for t in name.replace("_", "-").split("-")
                     if t and t.lower() not in GENERIC and t.lower() != "lab"]
            term = "-".join(terms) if terms else name
            best = None
            items = _search(term, owner)
            for it in items:
                full = it.get("full_name", "")
                rname = full.split("/")[-1].lower()
                stars = int(it.get("stargazers_count") or 0)
                if full.split("/")[0].lower() != owner.lower():
                    continue
                exact = rname == term.lower()
                prefix = rname.startswith(term.lower()) and len(term) >= 5
                if not (exact or prefix) or stars < 30:
                    continue
                score = (100 if exact else 60) + min(stars, 20000) / 1000.0
                if best is None or score > best[0]:
                    best = (score, it)
            if best:
                it = best[1]
                return num, {
                    "status": "alias", "slug": row["slug"],
                    "full_name": it["full_name"], "candidate": it["full_name"],
                    "license": (it.get("license") or {}).get("spdx_id") or "NOASSERTION",
                    "stars": int(it.get("stargazers_count") or 0),
                    "size_kb": int(it.get("size") or 0),
                    "archived": bool(it.get("archived")),
                    "language": it.get("language") or "",
                    "description": (it.get("description") or "")[:300],
                    "method": "search-owner",
                }
            return num, {"status": "none", "slug": row["slug"], "method": "search-owner"}

        with ThreadPoolExecutor(max_workers=1) as pool:
            for i, (num, res) in enumerate(pool.map(find, list(rest.items())), 1):
                resolved[num] = res
                if i % 25 == 0:
                    print("  %d/%d searched (api %d, aliases %d)"
                          % (i, len(rest), _SEARCHES["n"],
                             sum(1 for v in resolved.values() if v["status"] == "alias")), flush=True)
                    _save(resolved, rows)
        print("pass B searches: %d" % _SEARCHES["n"])

    for num, row in todo.items():
        resolved.setdefault(num, {"status": "none", "slug": row["slug"],
                                  "method": "stem", "reason": "no deterministic or same-owner match"})
    _save(resolved, rows)
    alias = sum(1 for v in resolved.values() if v["status"] == "alias")
    print("STRICT aliases %d · no-upstream %d · rows %d" % (alias, len(resolved) - alias, len(resolved)))
    return 0


def _save(resolved: dict, rows: dict) -> None:
    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_file": "brain/data/empire_user_list_650v11.txt",
        "policy": "deterministic stems + same-owner search only; no unrelated repo accepted",
        "counts": {
            "alias": sum(1 for v in resolved.values() if v["status"] == "alias"),
            "none": sum(1 for v in resolved.values() if v["status"] == "none"),
            "direct": sum(1 for v in rows.values() if v.get("status") == "ok"),
        },
        "rows": resolved,
    }
    tmp = OUT_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    tmp.replace(OUT_FILE)


if __name__ == "__main__":
    sys.exit(main())

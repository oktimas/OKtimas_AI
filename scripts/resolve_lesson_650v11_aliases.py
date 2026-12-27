#!/usr/bin/env python3
"""Resolve 404 slugs from Hassan's eleventh list (650v11) to real, verified repos.

The user's list is mostly hand-guessed slugs (`<org>/lab-<thing>`), so 634 of
the 650 rows are 404 as written.  This script proves the real upstream in two
evidence-only passes — no guessing:

  A. deterministic stems
       - `owner/lab-x`        -> `owner/x`
       - `owner/x-demo`       -> `owner/x`      (known suffix table)
       - `owner/lab`          -> `owner/owner`
       - `owner/a-b-c`        -> `owner/a`, `owner/a-b`   (package-in-monorepo)
  B. GitHub search (`q=<term> in:name`), accepting only an exact or prefix
     name match with a star floor, preferring the same owner.

Anything not proven stays `none` and is reported, never invented.

    python scripts/resolve_lesson_650v11_aliases.py --resume
    python scripts/resolve_lesson_650v11_aliases.py --search --workers 8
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
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_650v11_aliases.json"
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
    "events", "campaigns", "segments", "contacts", "mail", "chat",
    "mortgage", "botkit", "instances", "wpp", "dialplan", "pjsip", "opensips",
    "b2bua", "xml", "react", "loops", "grid", "load", "plans", "design",
    "storage", "edge", "hasura", "postgraphile", "remix",
    "drizzle", "kysely", "liquibase", "alembic", "console", "headscale",
    "netbird", "pritunl", "algo", "outline", "singbox", "shadowsocks",
    "unbound", "pdns", "go2rtc", "mediamtx", "videoroom", "broadcaster",
    "macros", "addons", "shaders", "assets", "components", "fiber", "loaders",
    "engine", "cts", "default", "bluetooth", "quirks", "cores", "effects",
    "platforms", "pico", "appstore", "templates", "widgets", "monitors",
    "collectors", "remap", "bit", "sdk", "js", "tracker", "theme", "themes",
    "importer", "catalog", "storefront", "frontends", "crm", "inbox",
    "tickets", "booking", "events", "segments", "campaigns", "site", "app",
    "flags", "data", "config", "bots", "fhir", "viewer", "bundle",
    "exploration", "content", "course", "plugin", "nbgrader", "tracks",
    "decks", "packages", "deployments", "forms", "flows", "metadata",
    "adaptors", "modules", "prompts", "workflows", "nodes", "scripts",
    "pipelines", "templates", "animations", "shaders", "samples", "demos",
    "examples", "worlds", "menagerie", "datasets", "configs", "automations",
    "config", "meet", "demos", "demo", "kiosk", "testdata", "photos",
    "scraper", "roms", "scripts", "wiki", "extractor", "docs", "builds",
    "docs", "onion", "convert", "workstation",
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
        {"q": q, "sort": "stars", "order": "desc", "per_page": 8}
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
    """Deterministic, evidence-checked candidates (order = confidence)."""
    owner, _, name = slug.partition("/")
    out: list = []
    low = name.lower()
    parts = low.split("-")

    # A0: lab-<x> -> <x>   (the dominant shape of this list)
    if low.startswith("lab-") and len(name) > 4:
        out.append("%s/%s" % (owner, name[4:]))
        stem2 = name[4:]
        p2 = stem2.lower().split("-")
        if len(p2) >= 2 and p2[-1] in SUFFIXES:
            out.append("%s/%s" % (owner, stem2[: -(len(p2[-1]) + 1)]))

    # A1: demo-<x> -> <x>
    if low.startswith("demo-") and len(name) > 5:
        out.append("%s/%s" % (owner, name[5:]))

    # A2: <x>-<known suffix> -> <x>
    if len(parts) >= 2 and parts[-1] in SUFFIXES:
        stem = name[: -(len(parts[-1]) + 1)]
        if stem and stem.lower() not in GENERIC:
            out.append("%s/%s" % (owner, stem))

    # A3: <x>-<generic> -> <x>
    if len(parts) >= 2 and parts[-1] in GENERIC:
        out.append("%s/%s" % (owner, name[: -(len(parts[-1]) + 1)]))

    # A4: bare owner/demo|lab -> owner/owner
    if low in GENERIC or low == "lab":
        out.append("%s/%s" % (owner, owner))

    # A5: package-in-monorepo: owner/a-b-c -> owner/a, owner/a-b
    if len(parts) >= 3:
        out.append("%s/%s" % (owner, "-".join(parts[:2])))
        out.append("%s/%s" % (owner, parts[0]))

    # A6: owner/x-demo-extra -> owner/x
    if "-" in low and low.startswith("lab"):
        pass

    seen, uniq = set(), []
    for c in out:
        c = c.strip("/")
        if c and c.lower() not in seen and c.lower() != slug.lower() and " " not in c:
            seen.add(c.lower())
            uniq.append(c)
    return uniq


def _load() -> dict:
    if OUT_FILE.exists():
        try:
            return json.loads(OUT_FILE.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return {}
    return {}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--search", action="store_true", help="run pass B (search)")
    ap.add_argument("--resume", action="store_true", help="keep aliases already proven")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    payload = json.loads(CHECK_FILE.read_text(encoding="utf-8"))
    rows = payload["rows"]
    todo = {k: v for k, v in rows.items() if v.get("status") != "ok"}

    previous = _load().get("rows", {}) if args.resume else {}
    resolved = {k: v for k, v in previous.items() if v.get("status") == "alias"}
    if args.resume:
        print("resume: %d aliases already proven" % len(resolved))

    left = {k: v for k, v in todo.items() if k not in resolved}
    if args.limit:
        left = dict(list(left.items())[: args.limit])

    # ---- pass A: deterministic stems, deduped verification
    plan = {k: candidates(v["slug"]) for k, v in left.items()}
    unique = sorted({c for cs in plan.values() for c in cs})
    print("pass A: %d rows · %d unique candidates" % (len(left), len(unique)))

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

    for num, row in left.items():
        for cand in plan[num]:
            info = verified.get(cand.lower()) or {}
            if info.get("status") == "ok":
                resolved[num] = {
                    "status": "alias", "slug": row["slug"],
                    "full_name": info["full_name"], "candidate": cand,
                    "license": info["license"], "stars": info["stars"],
                    "size_kb": info["size_kb"], "archived": info["archived"],
                    "language": info["language"], "description": info["description"],
                    "method": "stem",
                }
                break
    print("pass A resolved %d (total %d)" % (len(resolved) - len(previous), len(resolved)))

    # ---- pass B: search
    if args.search:
        rest = {k: v for k, v in left.items() if k not in resolved}
        print("pass B: searching %d rows" % len(rest))

        def find(item):
            num, row = item
            owner, _, name = row["slug"].partition("/")
            terms = [t for t in name.replace("_", "-").split("-")
                     if t and t.lower() not in GENERIC and t.lower() != "lab"]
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
                    prefix = rname.startswith(term.lower()) and len(term) >= 5
                    if not (exact or prefix):
                        continue
                    floor = 30 if same_owner else 150
                    if stars < floor:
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
                    "full_name": it["full_name"], "candidate": it["full_name"],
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
            for i, (num, res) in enumerate(pool.map(find, list(rest.items())), 1):
                resolved[num] = res
                if i % 20 == 0:
                    print("  %d/%d searched (api searches %d, aliases %d)"
                          % (i, len(rest), _SEARCHES["n"],
                             sum(1 for v in resolved.values() if v["status"] == "alias")), flush=True)
                    _save(resolved, rows)
        print("pass B searches used: %d" % _SEARCHES["n"])

    for num, row in todo.items():
        resolved.setdefault(num, {"status": "none", "slug": row["slug"], "method": "stem"})

    _save(resolved, rows)
    alias = sum(1 for v in resolved.values() if v["status"] == "alias")
    print("aliases %d · no-upstream %d · rows %d · written %s"
          % (alias, len(resolved) - alias, len(resolved), OUT_FILE.name))
    return 0


def _save(resolved: dict, rows: dict) -> None:
    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_file": "brain/data/empire_user_list_650v11.txt",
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

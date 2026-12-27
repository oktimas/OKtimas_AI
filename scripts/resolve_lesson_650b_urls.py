"""Resolve/verify every row of Hassan's sixth list (650 docs/examples rows).

The list points at many doc/example subpaths that do not exist as repositories
(`owner/repo-docs`, `owner/docs`, `owner/examples`).  This resolver never guesses
a project silently — it records evidence:

  1. `GET /repos/{slug}` 200            -> verified
  2. `GET /repos/{parent}` 200          -> mapped (strip docs/examples/wiki suffix)
  3. owner's most-starred repo (search) -> mapped (owner fallback, candidate kept)
  4. otherwise                          -> missing  (row becomes `x`)

Output (resumable): brain/data/empire_lesson_650b_resolution.json

    python scripts/resolve_lesson_650b_urls.py --limit 20
    python scripts/resolve_lesson_650b_urls.py
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650b as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_lesson_650b_resolution.json"


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
HEAD = {"User-Agent": "oktimas-resolver-650b", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN

_SUFFIX = re.compile(r"(?:[-_]?(?:docs?|documentation|examples?|wiki|samples?|cookbook|cookbook-js|"
                     r"docs-v2|docs\.getdbt\.com|handbook|guide|recipes|plugins|templates|"
                     r"components|pieces|functions|models|site|evals?|evals-docs|"
                     r"evals-docs|datasets|speech-data|data|gallery|demo|demo-v3|tutorials|"
                     r"tutorials|repo))$", re.I)


def _get(url: str) -> tuple[int, dict]:
    req = urllib.request.Request(url, headers=HEAD)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return exc.code, {}
    except Exception:
        return 0, {}


def _exists(slug: str) -> bool:
    status, _ = _get("https://api.github.com/repos/" + slug)
    return status == 200


def _parent_candidates(slug: str) -> list:
    owner, _, name = slug.partition("/")
    out = []
    for suffix in ("-docs", "_docs", "-wiki", "-examples", "-samples", "-cookbook",
                   "-plugins", "-templates", "-components", "-pieces", "-functions",
                   "-models", "-site", "-evals", "-data", "-data-v2", "-docs-v2",
                   "-cli", "-app", "-ui", "-server", "-api", "-tools", "-sdk",
                   "-journey", "-solutions", "-recipes", "-gallery", "-demo"):
        if name.lower().endswith(suffix) and len(name) > len(suffix):
            out.append(owner + "/" + name[: -len(suffix)])
    if name.lower() in ("docs", "doc", "examples", "wiki", "documentation", "handbook",
                        "guide", "recipes", "plugins", "templates", "components",
                        "pieces", "functions", "models", "site", "data", "gallery"):
        out.append(owner)
    return out


def _owner_best(owner: str) -> tuple[str, int]:
    query = urllib.parse.quote("user:%s" % owner)
    status, data = _get("https://api.github.com/search/repositories?q=%s&sort=stars&order=desc&per_page=1" % query)
    if status != 200:
        return "", 0
    items = data.get("items") or []
    if not items:
        return "", 0
    best = items[0]
    return str(best.get("full_name") or ""), int(best.get("stargazers_count") or 0)


def resolve(slug: str) -> dict:
    if _exists(slug):
        return {"given": slug, "resolved": slug, "status": "verified", "stars": None}
    for cand in _parent_candidates(slug):
        if cand == slug:
            continue
        if "/" in cand and _exists(cand):
            return {"given": slug, "resolved": cand, "status": "mapped", "via": "suffix"}
        time.sleep(0.2)
    owner = slug.split("/", 1)[0]
    best, stars = _owner_best(owner)
    if best and best.lower() != slug.lower():
        return {"given": slug, "resolved": best, "status": "mapped", "via": "owner-best",
                "stars": stars}
    return {"given": slug, "resolved": "", "status": "missing", "candidates": []}


def load() -> dict:
    try:
        rows = json.loads(OUT.read_text(encoding="utf-8"))
        return {str(r["given"]).lower(): r for r in rows if isinstance(r, dict)}
    except Exception:
        return {}


def save(cache: dict) -> None:
    rows = sorted(cache.values(), key=lambda r: str(r.get("given", "")).lower())
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, OUT)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    cache = load()
    todo = [r for r in ub.rows() if r["is_repo"] and (args.force or r["slug_lower"] not in cache)]
    if args.limit:
        todo = todo[: args.limit]
    print("resolving %d rows (cached %d, token %s)" % (len(todo), len(cache), "yes" if TOKEN else "no"),
          flush=True)
    done = 0
    for row in todo:
        res = resolve(row["slug"])
        res["num"] = row["num"]
        cache[row["slug_lower"]] = res
        done += 1
        if res["status"] == "missing":
            print("  MISSING %s" % row["slug"], flush=True)
        if done % 20 == 0:
            save(cache)
            print("  %d/%d" % (done, len(todo)), flush=True)
        time.sleep(0.25)
    save(cache)
    counts: dict = {}
    for r in cache.values():
        counts[r.get("status", "?")] = counts.get(r.get("status", "?"), 0) + 1
    print("saved %d rows: %s" % (len(cache), json.dumps(counts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

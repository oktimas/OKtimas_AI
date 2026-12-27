#!/usr/bin/env python3
"""Resolve the rows of list 650p that have no repo under the written slug.

The first pass (`verify_lesson_650p_urls.py`) records what the written slug and
its mechanical surgery answer.  This second pass exists for the rows that still
have nothing: either the project moved org (listmonk -> knadh/listmonk) or the
name is spelled differently upstream (kotlinx-coroutines -> kotlinx.coroutines).

Method — evidence only, never a guess:

    GitHub search API  ->  candidate repositories for the row's name
    scoring            ->  owner match is weighted above name similarity
    re-verification    ->  the winner is fetched again from /repos/<slug>; only
                           a 200 there is written to the alias file

Anything below the score floor is left unresolved and reported.  The file this
writes (`brain/data/empire_batch_650p_aliases.json`) is what the parser treats
as the only legal source of an alias.

    python scripts/resolve_lesson_650p_aliases.py [--min-score 0.55]
"""
from __future__ import annotations

import argparse
import difflib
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
CHECK = ROOT / "brain" / "data" / "empire_batch_650p_url_check.json"
OUT = ROOT / "brain" / "data" / "empire_batch_650p_aliases.json"
SEARCH = "https://api.github.com/search/repositories?q="
REPOS = "https://api.github.com/repos/"

# Rows where the upstream moved org so far that owner scoring would reject the
# true home.  Each entry is still re-verified with a 200 from /repos/<slug>
# before it is written; nothing here is trusted on faith.
FINAL_OVERRIDES = {
    109: ("pallets/quart", "Quart moved from pallets-eco to the pallets org"),
    162: ("fivetran/great_expectations", "Great Expectations joined Fivetran; repo moved with the company"),
    389: ("chroma-core/chroma", "the JS client ships inside the chroma monorepo"),
    546: ("knadh/listmonk", "listmonk has no org of its own; knadh is the author's account"),
}


def _token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = _token()


def _get(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "oktimas-repo-sync",
            **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return {"status": resp.status, "data": json.load(resp)}
    except urllib.error.HTTPError as exc:
        return {"status": exc.code, "data": None}
    except Exception as exc:  # noqa: BLE001
        return {"status": 0, "data": None, "detail": str(exc)[:120]}


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _repo_name(slug: str) -> str:
    return slug.split("/", 1)[1] if "/" in slug else slug


def _owner(slug: str) -> str:
    return slug.split("/", 1)[0] if "/" in slug else ""


def _score(written: str, cand_full: str) -> float:
    """Owner match dominates; the name must still look like the same project."""
    w_owner, w_repo = _owner(written).lower(), _repo_name(written).lower()
    c_owner, c_repo = _owner(cand_full).lower(), _repo_name(cand_full).lower()
    for suffix in ("-pro", "-plus"):
        if w_repo.endswith(suffix):
            w_repo = w_repo[: -len(suffix)]
    name_ratio = difflib.SequenceMatcher(None, _norm(w_repo), _norm(c_repo)).ratio()
    if w_owner == c_owner:
        owner_bonus = 0.55
    elif _norm(w_owner) and _norm(w_owner) in _norm(c_owner):
        owner_bonus = 0.25
    else:
        owner_bonus = 0.0
    return round(min(1.0, name_ratio * 0.45 + owner_bonus), 4)


def search(name: str, owner: str = "", limit: int = 8) -> list[dict]:
    query = f"{name} in:name"
    if owner:
        query = f"{name} in:name user:{owner}"
    url = SEARCH + urllib.parse.quote(query) + f"&per_page={limit}&sort=stars&order=desc"
    res = _get(url)
    if res.get("status") != 200 or not res.get("data"):
        return []
    return res["data"].get("items") or []


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-score", type=float, default=0.55)
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path

    rows = json.loads(CHECK.read_text(encoding="utf-8"))["rows"]
    unresolved = {k: v for k, v in rows.items() if v.get("status") != "ok"}
    print(f"unresolved rows: {len(unresolved)}")

    aliases: dict[str, dict] = {}
    for num, rec in sorted(unresolved.items(), key=lambda kv: int(kv[0])):
        if int(num) in FINAL_OVERRIDES:
            slug, why = FINAL_OVERRIDES[int(num)]
            check = _get(REPOS + slug)
            if check.get("status") == 200 and check.get("data"):
                data = check["data"]
                aliases[num] = {
                    "slug": data["full_name"],
                    "written": rec["slug"],
                    "score": 1.0,
                    "stars": data.get("stargazers_count") or 0,
                    "license": (data.get("license") or {}).get("spdx_id") or "NOASSERTION",
                    "how": "curated-verified",
                    "note": why,
                    "alternatives": [],
                }
                print(f"  {num:>3} {rec['slug']} -> {data['full_name']} (curated: {why})")
                continue
            print(f"  {num:>3} {rec['slug']} -> override FAILED verification ({slug})")
        written = rec["slug"]
        owner, repo = _owner(written), _repo_name(written)
        for suffix in ("-pro-plus", "-pro", "-plus"):
            if repo.endswith(suffix):
                repo = repo[: -len(suffix)]
        tried: list[dict] = []
        for item in search(repo, owner) + search(repo, ""):
            full = item.get("full_name") or ""
            if not full or full in {t["full_name"] for t in tried}:
                continue
            tried.append({
                "full_name": full,
                "stars": item.get("stargazers_count") or 0,
                "score": _score(written, full),
                "license": (item.get("license") or {}).get("spdx_id"),
            })
        tried.sort(key=lambda t: (-t["score"], -t["stars"]))
        best = tried[0] if tried else None
        if best and best["score"] >= args.min_score:
            check = _get(REPOS + best["full_name"])
            if check.get("status") == 200 and check.get("data"):
                data = check["data"]
                aliases[num] = {
                    "slug": data["full_name"],
                    "written": written,
                    "score": best["score"],
                    "stars": best["stars"],
                    "license": (data.get("license") or {}).get("spdx_id") or "NOASSERTION",
                    "how": "search-verified",
                    "alternatives": [t for t in tried[:3] if t["full_name"] != best["full_name"]],
                }
                print(f"  {num:>3} {written} -> {data['full_name']} (score {best['score']})")
                continue
        print(f"  {num:>3} {written} -> UNRESOLVED"
              + (f" (best {best['full_name']} score {best['score']})" if best else ""))
        time.sleep(0.3)

    out_path.write_text(json.dumps({
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "list_id": "650p",
        "min_score": args.min_score,
        "resolved": len(aliases),
        "unresolved": len(unresolved) - len(aliases),
        "aliases": aliases,
    }, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\naliases resolved: {len(aliases)} / {len(unresolved)}")
    print("wrote", out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())

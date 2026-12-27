#!/usr/bin/env python3
"""Resolve 404 rows of Hassan's ninth list (650d) to the real GitHub repo.

The list is never repaired in place.  For every row whose slug returned 404 in
`empire_batch_650d_url_check.json` this script asks GitHub's search API and only
accepts a hit that is *verified*, in this order:

    exact-name   repo name (normalised) equals the row's repo name
    owner+name   same owner and the name contains the row's name
    renamed      the 404 owner has a repo whose name matches exactly

Anything else is left unresolved — `none` — and reported with its candidates
so a human can decide.  Nothing is guessed into the manifest.

Writes `brain/data/empire_batch_650d_aliases.json`:

    {"aliases": {num: {slug, license, size_kb, archived, default_branch,
                       listed_as, how}},
     "candidates": {num: [ {full_name, stars, license} ... ]},
     "unresolved": {num: [reason, ...]}}

Resumable: rows already resolved are skipped, keep the file, re-run free.

Run: python scripts/resolve_lesson_650d_aliases.py [--workers 1] [--limit N]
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
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650d.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650d_url_check.json"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_650d_aliases.json"
SEARCH = "https://api.github.com/search/repositories?q="
REPO = "https://api.github.com/repos/"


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
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def _search(query: str) -> list[dict]:
    data = _get(SEARCH + urllib.parse.quote(query, safe="+:=") + "&per_page=8")
    return data.get("items") or []


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(text).lower())


def _meta(item: dict) -> dict:
    return {
        "slug": item.get("full_name") or "",
        "license": (item.get("license") or {}).get("spdx_id") or "NOASSERTION",
        "size_kb": int(item.get("size") or 0),
        "archived": bool(item.get("archived")),
        "default_branch": item.get("default_branch") or "main",
        "stars": int(item.get("stargazers_count") or 0),
        "description": (item.get("description") or "")[:160],
    }


def _pick(row_slug: str, items: list[dict]) -> tuple[dict | None, str]:
    owner, _, name = row_slug.partition("/")
    want = _norm(name)
    want_owner = _norm(owner)
    # Auto-accept ONLY when the owner is identical (case/spelling aside).  An
    # exact name under a different owner is a fork far more often than a real
    # move, so those are returned as candidates for human review — never
    # integrated on a guess.
    exact = [i for i in items
             if _norm(i.get("name") or "") == want
             and _norm(i["owner"]["login"]) == want_owner]
    if exact:
        exact.sort(key=lambda i: -int(i.get("stargazers_count") or 0))
        return _meta(exact[0]), "owner-exact"
    return None, "none"


def load_rows() -> dict[int, str]:
    rows: dict[int, str] = {}
    for raw in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 2:
            continue
        try:
            rows[int(parts[0])] = parts[1]
        except ValueError:
            continue
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sleep", type=float, default=2.2,
                    help="seconds between search calls (search limit is 30/min)")
    args = ap.parse_args()

    rows = load_rows()
    checks = json.loads(CHECK_FILE.read_text(encoding="utf-8")).get("rows", {})
    out: dict = {"aliases": {}, "candidates": {}, "unresolved": {}}
    if OUT_FILE.exists():
        try:
            out = json.loads(OUT_FILE.read_text(encoding="utf-8"))
            out.setdefault("aliases", {})
            out.setdefault("candidates", {})
            out.setdefault("unresolved", {})
        except Exception:
            pass
    done = set(out["aliases"]) | set(out["unresolved"])

    todo = []
    for num_s, rec in checks.items():
        num = int(num_s)
        if rec.get("status") == "ok":
            continue
        if num_s in done:
            continue
        slug = rows.get(num) or rec.get("slug") or ""
        if not slug:
            continue
        todo.append((num, slug))
    if args.limit:
        todo = todo[: args.limit]
    print(f"rows {len(rows)} | 404 rows to resolve: {len(todo)} | already done {len(done)}")

    for i, (num, slug) in enumerate(todo, 1):
        name = slug.partition("/")[2]
        queries = [f"{name} in:name", f"{name}"]
        found = None
        how = "none"
        cands: list = []
        for q in queries:
            try:
                items = _search(q)
            except urllib.error.HTTPError as exc:
                print(f"  {num} search http {exc.code} — stop, resume later")
                OUT_FILE.write_text(json.dumps(out, indent=1, ensure_ascii=False),
                                    encoding="utf-8")
                return 1
            cands = [{"full_name": i["full_name"],
                      "owner": i["owner"]["login"],
                      "name": i.get("name") or "",
                      "stars": int(i.get("stargazers_count") or 0),
                      "license": (i.get("license") or {}).get("spdx_id") or "NOASSERTION",
                      "desc": (i.get("description") or "")[:100]} for i in items[:6]]
            found, how = _pick(slug, items)
            if found or cands:
                break
            time.sleep(args.sleep)
        if found:
            found["listed_as"] = slug
            found["how"] = how
            # verify the pick really exists (search can lag renames)
            try:
                live = _get(REPO + found["slug"])
                found["slug"] = live.get("full_name") or found["slug"]
                found["archived"] = bool(live.get("archived"))
                found["default_branch"] = live.get("default_branch") or "main"
                found["license"] = ((live.get("license") or {}).get("spdx_id")
                                    or found["license"] or "NOASSERTION")
            except urllib.error.HTTPError:
                found, how = None, "none"
        if found:
            out["aliases"][str(num)] = found
            out["candidates"][str(num)] = cands
            print(f"  {num} {slug} -> {found['slug']} [{how}] ({found['license']})")
        else:
            out["unresolved"][str(num)] = {"listed_as": slug, "candidates": cands}
            print(f"  {num} {slug} -> UNRESOLVED ({len(cands)} candidates)")
        if i % 10 == 0:
            OUT_FILE.write_text(json.dumps(out, indent=1, ensure_ascii=False),
                                encoding="utf-8")
            print(f"  … {i}/{len(todo)}")
        time.sleep(args.sleep)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_file": str(LIST_FILE.relative_to(ROOT)).replace("\\", "/"),
        "aliases": dict(sorted(out["aliases"].items(), key=lambda kv: int(kv[0]))),
        "candidates": out["candidates"],
        "unresolved": dict(sorted(out["unresolved"].items(), key=lambda kv: int(kv[0]))),
    }
    OUT_FILE.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"resolved aliases: {len(out['aliases'])} | unresolved: {len(out['unresolved'])}")
    print("wrote", OUT_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())

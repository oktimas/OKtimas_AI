#!/usr/bin/env python3
"""Reconcile the live clone scan (hassan500_live_clone_dirs.txt) with Hassan's
500-repo list, so already-present clones are credited and we only fetch the rest.

Reads:
  repo_sync/state/hassan500_live_clone_dirs.txt   "path|owner__name"
  repo_sync/targets/hassan_500_2026-12-19.txt     the 500 list
Writes:
  repo_sync/state/hassan500_live_match.json
  repo_sync/targets/hassan500_truly_missing.txt
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / "repo_sync" / "targets" / "hassan_500_2026-12-19.txt"
LIVE = ROOT / "repo_sync" / "state" / "hassan500_live_clone_dirs.txt"
OUT_JSON = ROOT / "repo_sync" / "state" / "hassan500_live_match.json"
OUT_TXT = ROOT / "repo_sync" / "targets" / "hassan500_truly_missing.txt"

RE_URL = re.compile(r"github\.com[/:]([^/\s]+)/([^/\s#?]+)", re.I)


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def read_list() -> list[str]:
    out, seen = [], set()
    for line in LIST.read_text(encoding="utf-8").splitlines():
        m = RE_URL.search(line.strip())
        if not m:
            continue
        slug = f"{m.group(1)}/{m.group(2)}".replace(".git", "")
        if slug.lower() not in seen:
            seen.add(slug.lower())
            out.append(slug)
    return out


def main() -> int:
    slugs = read_list()
    # normalized dir name -> path (owner__name). Also bare repo name -> path.
    by_full: dict[str, str] = {}
    by_name: dict[str, list[str]] = {}
    for line in LIVE.read_text(encoding="utf-8", errors="replace").splitlines():
        if "|" not in line:
            continue
        path, name = line.split("|", 1)
        owner, _, repo = name.partition("__")
        full_n = norm(owner + repo)
        by_full.setdefault(full_n, path)
        by_name.setdefault(norm(repo), []).append(path)

    matched, missing = {}, []
    for slug in slugs:
        owner, repo = slug.split("/", 1)
        hit = by_full.get(norm(owner + repo))
        if not hit:
            cands = by_name.get(norm(repo)) or []
            if len(cands) == 1:
                hit = cands[0]
        if hit:
            matched[slug] = hit
        else:
            missing.append(slug)

    OUT_JSON.write_text(json.dumps({
        "list": len(slugs),
        "matched": len(matched),
        "missing": len(missing),
        "clones": matched,
        "missing_slugs": missing,
    }, indent=1, ensure_ascii=False), encoding="utf-8")
    OUT_TXT.write_text("\n".join(missing) + ("\n" if missing else ""), encoding="utf-8")
    print(f"[reconcile] list={len(slugs)} already_cloned={len(matched)} missing={len(missing)}")
    print(f"[reconcile] -> {OUT_TXT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

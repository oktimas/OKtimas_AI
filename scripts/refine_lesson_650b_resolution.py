"""Refine 650b resolution: owner-best is only valid for generic doc/example names.

`owner/docs` -> owner's flagship repo is a good guess.  But `owner/specific-repo`
that 404s is usually a renamed/moved repo, and owner-best can land on an unrelated
project (`awslabs/mcp-server-bedrock` -> `git-secrets`).  For those rows we search
the repository name itself:

  * generic names (docs, examples, wiki, handbook, guide, recipes, plugins,
    templates, components, pieces, functions, models, site, data, gallery,
    samples, cookbook) keep the owner-best mapping;
  * specific names are re-resolved by `"{name}" in:name` and accepted only when
    the found repo name matches the requested name (exact or token-superset);
  * otherwise the row becomes `missing` (no silent wrong mapping).

    python scripts/refine_lesson_650b_resolution.py [--dry-run]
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

RES = ROOT / "brain" / "data" / "empire_lesson_650b_resolution.json"
GENERIC = {"docs", "doc", "documentation", "examples", "example", "wiki", "handbook",
           "guide", "recipes", "plugins", "templates", "components", "pieces",
           "functions", "models", "site", "data", "gallery", "samples", "cookbook",
           "docs-v2", "docs-js", "documentation", "docs.getdbt.com"}


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
HEAD = {"User-Agent": "oktimas-refine-650b", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN


def _search(name: str) -> list:
    url = ("https://api.github.com/search/repositories?q="
           + urllib.parse.quote('"%s" in:name' % name) + "&sort=stars&order=desc&per_page=10")
    req = urllib.request.Request(url, headers=HEAD)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
        return data.get("items") or []
    except urllib.error.HTTPError:
        return []
    except Exception:
        return []


def _name_of(slug: str) -> str:
    return slug.split("/", 1)[1].lower()


def _accept(requested: str, candidate: str) -> bool:
    req = re.sub(r"[^a-z0-9]+", "-", requested.lower()).strip("-")
    cand = re.sub(r"[^a-z0-9]+", "-", candidate.lower()).strip("-")
    return bool(req) and (cand == req or cand.startswith(req + "-") or cand.endswith("-" + req)
                          or req in cand)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    rows = json.loads(RES.read_text(encoding="utf-8"))
    flipped = kept = searched = 0
    for row in rows:
        if row.get("via") != "owner-best":
            continue
        given = str(row.get("given", ""))
        name = _name_of(given)
        if name in GENERIC:
            kept += 1
            continue
        searched += 1
        best = ""
        for item in _search(name):
            full = str(item.get("full_name") or "")
            if _accept(name, _name_of(full)):
                best = full
                break
        if best:
            row["resolved"] = best
            row["via"] = "name-search"
            row["stars"] = None
        else:
            row["resolved"] = ""
            row["status"] = "missing"
            row["via"] = "refined-out"
            flipped += 1
        time.sleep(0.6)
    print("owner-best kept(generic) %d · name-searched %d · became missing %d" % (
        kept, searched, flipped))
    if args.dry_run:
        return 0
    tmp = RES.with_suffix(".tmp")
    tmp.write_text(json.dumps(sorted(rows, key=lambda r: str(r.get("given", "")).lower()),
                              indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, RES)
    print("wrote %s" % RES.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())

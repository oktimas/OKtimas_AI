"""Verify every row of Hassan's 500d19 list against GitHub, evidence first.

Policy (stricter than the docs batch — these are direct repo links):

  1. `GET /repos/{slug}` 200  -> verified, keep
  2. 404 -> search `"{name}" in:name`; accept only a candidate whose repo name
     equals or token-contains the requested name (handles renames such as
     `mendableai/firecrawl` -> `firecrawl/firecrawl`)  -> mapped
  3. otherwise -> missing (`x`), never a guessed owner fallback

The list file is rewritten in place (backup `.bak`) with resolved slugs, and the
evidence is stored in `brain/data/empire_lesson_500d19_resolution.json`.

    python scripts/verify_lesson_500d19_urls.py --dry-run
    python scripts/verify_lesson_500d19_urls.py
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

from brain import user_batch_500d19 as ub  # noqa: E402

LIST = ROOT / "brain" / "data" / "empire_user_list_500d19.txt"
OUT = ROOT / "brain" / "data" / "empire_lesson_500d19_resolution.json"


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
HEAD = {"User-Agent": "oktimas-verify-500d19", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN


def _get(url: str):
    req = urllib.request.Request(url, headers=HEAD)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return exc.code, {}
    except Exception:
        return 0, {}


def _exists(slug: str) -> bool:
    return _get("https://api.github.com/repos/" + slug)[0] == 200


def _search(name: str) -> str:
    url = ("https://api.github.com/search/repositories?q="
           + urllib.parse.quote('"%s" in:name' % name) + "&sort=stars&order=desc&per_page=10")
    status, data = _get(url)
    if status != 200:
        return ""
    req = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    for item in data.get("items") or []:
        full = str(item.get("full_name") or "")
        cand = re.sub(r"[^a-z0-9]+", "-", full.split("/")[-1].lower()).strip("-")
        if req and (cand == req or cand.startswith(req + "-") or cand.endswith("-" + req)
                    or req in cand):
            return full
    return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    lines = LIST.read_text(encoding="utf-8").splitlines()
    evidence = []
    stats = {"verified": 0, "mapped": 0, "missing": 0}
    used = set()
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = re.match(r"^(\d+)\|([^|]+)(\|[a-z]*)?$", stripped)
        if not m:
            continue
        num, slug = int(m.group(1)), m.group(2)
        if slug == "-":
            continue
        if _exists(slug):
            resolved, status = slug, "verified"
        else:
            found = _search(slug.split("/")[-1])
            resolved, status = (found, "mapped") if found else ("", "missing")
            time.sleep(0.5)
        key = resolved.lower()
        if status != "missing" and key in used:
            resolved, status = "", "missing"  # duplicate of an earlier row
        if status != "missing":
            used.add(key)
            lines[i] = "%d|%s" % (num, resolved)
        else:
            lines[i] = "%d|-|x" % num
        stats[status] += 1
        evidence.append({"num": num, "given": slug, "resolved": resolved, "status": status})
        print("%3d %-52s -> %-9s %s" % (num, slug, status, resolved or "-"), flush=True)

    print(json.dumps(stats))
    if args.dry_run:
        return 0
    OUT.write_text(json.dumps(evidence, indent=1, ensure_ascii=False), encoding="utf-8")
    bak = LIST.with_suffix(".txt.bak")
    bak.write_text("\n".join(LIST.read_text(encoding="utf-8").splitlines()) + "\n", encoding="utf-8")
    tmp = LIST.with_suffix(".tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp, LIST)
    print("wrote %s (+ evidence %s)" % (LIST.name, OUT.name))
    return 0


if __name__ == "__main__":
    sys.exit(main())

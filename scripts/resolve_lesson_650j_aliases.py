#!/usr/bin/env python3
"""Resolve the 12 rows of batch 650j whose written slug is 404 on GitHub.

Method (same discipline as every earlier batch): a guess is never trusted.
Each candidate is checked with `GET /repos/<candidate>`; only a 200 is recorded.
Candidates come from two sources, in this order:

  1. a small hand-curated table where the upstream move is publicly known
     (e.g. `listmonk/listmonk` -> `knadh/listmonk`),
  2. GitHub code/repo search on the row's user label.

A row that resolves nowhere stays `none` and is reported, never invented.

Output: brain/data/empire_batch_650j_aliases.json
        {"aliases": {"<num>": {slug, listed_as, license, size_kb, ...}}}

Run: python scripts/resolve_lesson_650j_aliases.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
LIST_FILE = DATA / "empire_user_list_650j.txt"
CHECK_FILE = DATA / "empire_batch_650j_url_check.json"
LABELS_FILE = DATA / "empire_batch_650j_labels.json"
OUT_FILE = DATA / "empire_batch_650j_aliases.json"

API = "https://api.github.com"

# publicly known renames / moves, verified below before use
CANDIDATES = {
    17: ["microsoft/onnxscript"],
    46: ["RooCodeInc/Roo-Code", "RooCodeInc/RooCode"],
    62: ["microsoft/magentic-one", "microsoft/autogen"],
    92: ["braintrustdata/braintrust-sdk", "braintrustdata/braintrust"],
    95: ["OpenRouterTeam/openrouter-typescript-sdk", "OpenRouterTeam/ai-sdk-provider"],
    102: ["cohere-ai/cohere-toolkit", "cohere-ai/toolkit"],
    166: ["wention/BeautifulSoup4", "jmoiron/beautifulsoup"],
    421: ["paypal/PayPal-Python-SDK", "paypal/paypal-python-sdk",
          "paypal/PayPal-REST-API-SDK", "paypal/paypal-server-sdk"],
    455: ["knadh/listmonk"],
    521: ["mrdoob/three.js"],
    553: ["orthanc-server/orthanc", "orthanc-team/orthanc"],
    605: ["CS-SI/Orekit", "orekit/orekit"],
}


def token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = token()


def _get(url: str) -> dict | None:
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "oktimas-repo-sync",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 429):
            time.sleep(20)
            return _get(url)
        return None
    except Exception:  # noqa: BLE001
        return None


def repo_info(full_name: str) -> dict | None:
    data = _get(f"{API}/repos/{full_name}")
    if not data or data.get("message"):
        return None
    return {
        "slug": data.get("full_name") or full_name,
        "license": (data.get("license") or {}).get("spdx_id") or "NOASSERTION",
        "size_kb": int(data.get("size") or 0),
        "archived": bool(data.get("archived")),
        "default_branch": data.get("default_branch") or "main",
        "stars": int(data.get("stargazers_count") or 0),
        "language": data.get("language") or "",
        "description": (data.get("description") or "")[:300],
    }


def search(label: str) -> list:
    if not label:
        return []
    q = urllib.parse.quote(label)
    data = _get(f"{API}/search/repositories?q={q}&sort=stars&per_page=5")
    if not data:
        return []
    out = []
    for item in (data.get("items") or [])[:5]:
        name = item.get("full_name") or ""
        desc = (item.get("description") or "").lower()
        # require the label to actually appear in the name or description
        if label.lower().split()[0] in (name + " " + desc).lower():
            out.append(name)
    return out


def rows() -> list:
    out = []
    for line in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = line.split("|")
        out.append({"num": int(p[0]), "slug": p[1].strip(),
                    "flag": p[2].strip() if len(p) > 2 else ""})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    checks = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"]
    labels = json.loads(LABELS_FILE.read_text(encoding="utf-8"))
    missing = [r for r in rows() if checks.get(str(r["num"]), {}).get("status") != "ok"]
    print(f"rows needing a canonical upstream: {len(missing)}")

    aliases, unresolved = {}, []
    for row in missing:
        num, slug = row["num"], row["slug"]
        label = labels.get(str(num), "")
        found = None
        tries = []
        for cand in CANDIDATES.get(num, []) + search(label):
            if cand in tries:
                continue
            tries.append(cand)
            info = repo_info(cand)
            if info:
                found = info
                break
            time.sleep(0.4)
        if found:
            aliases[str(num)] = {
                "listed_as": slug, "label": label, "method": "verified-candidate",
                **found,
                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
            print(f"  #{num} {slug} -> {found['slug']}  [{found['license']}, "
                  f"{found['size_kb']} KB, {found['stars']}*]")
        else:
            unresolved.append({"num": num, "slug": slug, "label": label,
                               "tried": tries[:6]})
            print(f"  #{num} {slug} -> NONE (tried {len(tries)})")

    if args.dry_run:
        print("dry-run: nothing written")
        return 0

    OUT_FILE.write_text(json.dumps({
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_file": "brain/data/empire_user_list_650j.txt",
        "aliases": aliases,
        "unresolved": unresolved,
    }, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    print(f"aliases {len(aliases)} | unresolved {len(unresolved)} -> {OUT_FILE.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

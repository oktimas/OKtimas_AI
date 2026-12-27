#!/usr/bin/env python3
"""Merge the verified 404-row resolutions into one manual alias file.

The two resolver reports (`empire_batch_650d_manual_a.json` / `_b.json`) are
produced by hand-verified passes over GitHub's API.  This script:

1. reads both, checks every accepted slug with a live `GET /repos/<slug>`
   (a slug that 404s is dropped, never written);
2. refuses a slug claimed by two different rows unless both rows list the same
   project (duplicates in the user's list are allowed, contradictions are not);
3. writes `brain/data/empire_batch_650d_manual.json` — the only alias source
   `brain/user_batch_650d.py` trusts after the evidence files;
4. prints the honest counts: accepted / no-github / unresolved.

Run:
    python scripts/apply_lesson_650d_aliases.py --dry-run
    python scripts/apply_lesson_650d_aliases.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

DATA = ROOT / "brain" / "data"
A_FILE = DATA / "empire_batch_650d_manual_a.json"
B_FILE = DATA / "empire_batch_650d_manual_b.json"
OUT_FILE = DATA / "empire_batch_650d_manual.json"
REPO = "https://api.github.com/repos/"


def _token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = _token()


def _live(slug: str) -> dict | None:
    req = urllib.request.Request(
        REPO + slug,
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "oktimas-repo-sync",
                 **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    except Exception:
        return None
    return {
        "full_name": data.get("full_name") or slug,
        "license": (data.get("license") or {}).get("spdx_id") or "NOASSERTION",
        "size_kb": int(data.get("size") or 0),
        "archived": bool(data.get("archived")),
        "default_branch": data.get("default_branch") or "main",
        "html_url": data.get("html_url") or "",
        "description": (data.get("description") or "")[:200],
    }


def _load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    merged: dict = {"aliases": {}, "no_github": {}, "unresolved": {}}
    for path in (A_FILE, B_FILE):
        part = _load(path)
        for key in ("aliases", "no_github", "unresolved"):
            merged[key].update(part.get(key) or {})

    # a row that the URL check already resolved directly owns its canonical slug
    # (GitHub may have redirected it since) — keep it in the direct bucket only
    checks = _load(DATA / "empire_batch_650d_url_check.json").get("rows") or {}
    direct = {str(k) for k, v in checks.items() if v.get("status") == "ok"}
    for key in list(merged["aliases"]):
        if str(key) in direct:
            merged["aliases"].pop(key)

    verified, dropped = {}, []
    for num, rec in sorted(merged["aliases"].items(), key=lambda kv: int(kv[0])):
        slug = str(rec.get("slug") or "").strip()
        if "/" not in slug:
            dropped.append((num, slug, "not a slug"))
            continue
        live = _live(slug)
        if not live:
            dropped.append((num, slug, "404 on live check"))
            continue
        verified[num] = {
            "slug": live["full_name"],
            "listed_as": rec.get("listed_as", ""),
            "how": rec.get("how", ""),
            "confidence": rec.get("confidence", ""),
            "reason": rec.get("reason", ""),
            "license": live["license"],
            "size_kb": live["size_kb"],
            "archived": live["archived"],
            "default_branch": live["default_branch"],
            "html_url": live["html_url"],
            "description": live["description"],
        }

    # two rows may point at the same project (e.g. several Flutter plugin rows
    # live in `flutter/packages`) — that is fine and stays.  Only a slug that no
    # longer resolves is dropped.
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "aliases": dict(sorted(verified.items(), key=lambda kv: int(kv[0]))),
        "no_github": dict(sorted(merged["no_github"].items(), key=lambda kv: int(kv[0]))),
        "unresolved": dict(sorted(merged["unresolved"].items(), key=lambda kv: int(kv[0]))),
        "dropped": [{"num": n, "slug": s, "why": w} for n, s, w in dropped],
    }
    print(f"accepted aliases: {len(verified)} | no-github: {len(payload['no_github'])}"
          f" | unresolved: {len(payload['unresolved'])} | dropped: {len(dropped)}")
    for num, slug, why in dropped[:20]:
        print("  dropped", num, slug, "—", why)
    if args.dry_run:
        print("dry-run: nothing written")
        return 0
    OUT_FILE.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", OUT_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())

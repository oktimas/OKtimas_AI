#!/usr/bin/env python
"""Fetch READMEs for repos that have no local clone (GitHub API, resumable).

Why: on 2026-12-10 the clone stores were saturated by 6 concurrent cloners
(122 git processes measured), so git clones were not a reliable source. A
README costs ~25 KB instead of a whole repository, and for curated index repos
it carries 100% of the value the agent needs.

Writes docs/repo911/readmes/<number>_<slug>.md and docs/repo911/READMES.json.
brain.repo911_core then treats these exactly like clone READMEs
(`content_path`), so catalog/search/readme work with no clone at all.

Usage
-----
    python scripts/repo911_fetch_readmes.py               # fill gaps
    python scripts/repo911_fetch_readmes.py --refresh     # re-fetch all
    python scripts/repo911_fetch_readmes.py --only 17,64
"""
from __future__ import annotations

import argparse
import base64
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs" / "repo911"
MANIFEST = DOCS / "MANIFEST.json"
INDEX = DOCS / "READMES.json"
OUT_DIR = DOCS / "readmes"
ENV = ROOT / ".env"
MAX_BYTES = 400_000


def token() -> str:
    if not ENV.is_file():
        return ""
    for line in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip().startswith("GITHUB_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def fetch(url: str, tok: str, timeout: int = 30) -> tuple[int, bytes, dict]:
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github.raw+json",
        "User-Agent": "oktimas-repo911-readmes",
        "X-GitHub-Api-Version": "2022-11-28",
        **({"Authorization": f"Bearer {tok}"} if tok else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read(MAX_BYTES), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        body = b""
        try:
            raw = exc.read(1200)
            try:
                body = base64.b64decode(json.loads(raw).get("content", "")) or raw
            except Exception:  # noqa: BLE001
                body = raw
        except Exception:  # noqa: BLE001
            pass
        return exc.code, body, dict(exc.headers or {})
    except Exception as exc:  # noqa: BLE001
        return 0, str(exc).encode(), {}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--only", default="")
    args = ap.parse_args()

    rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
    cache: dict[str, dict] = {}
    if INDEX.is_file():
        try:
            cache = json.loads(INDEX.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            cache = {}
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    only = {int(x) for x in args.only.replace(" ", "").split(",") if x} if args.only else set()
    tok = token()

    targets = []
    for r in rows:
        if r.get("upstream_gone"):
            continue
        if only and r["number"] not in only:
            continue
        path = OUT_DIR / f"{r['number']}_{r['slug']}.md"
        if path.is_file() and not args.refresh:
            continue
        targets.append(r)

    print(f"token={'yes' if tok else 'NO'} targets={len(targets)} cached={len(cache)}")

    ok = missing = failed = 0
    for idx, r in enumerate(targets, 1):
        status, body, headers = fetch(f"https://api.github.com/repos/{r['owner']}/{r['repo']}/readme", tok)
        path = OUT_DIR / f"{r['number']}_{r['slug']}.md"
        record = {
            "number": r["number"],
            "slug": r["slug"],
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "http": status,
            "bytes": 0,
            "file": "",
        }
        if status == 200 and body:
            path.write_bytes(body)
            record.update({"bytes": len(body), "file": path.name})
            ok += 1
        elif status == 404:
            missing += 1
        else:
            failed += 1
            record["error"] = body[:200].decode("utf-8", "replace")
            if status == 403 and b"rate limit" in body.lower():
                print("  rate limited — sleeping 70s")
                time.sleep(70)
        cache[str(r["number"])] = record
        if idx % 25 == 0 or idx == len(targets):
            INDEX.write_text(json.dumps(cache, indent=1), encoding="utf-8")
            print(f"  {idx}/{len(targets)} ok={ok} 404={missing} other={failed} "
                  f"rl={headers.get('X-RateLimit-Remaining','')} last=#{r['number']}")
        time.sleep(0.25)

    INDEX.write_text(json.dumps(cache, indent=1), encoding="utf-8")
    total = sum(v.get("bytes", 0) for v in cache.values())
    usable = sum(1 for v in cache.values() if v.get("file"))
    print(f"readmes usable={usable} · {total/1024/1024:.1f} MB · 404={missing} · other={failed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

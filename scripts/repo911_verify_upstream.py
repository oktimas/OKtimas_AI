#!/usr/bin/env python
"""Verify every repo911 upstream repo for real: existence, license, size, state.

Uses the GitHub REST API with the GITHUB_TOKEN from .env (never printed).
Writes docs/repo911/UPSTREAM.json incrementally, so the run is resumable.

Why this exists
---------------
Hassan's rule: license must be checked *before* anything is copied, and the six
"(check karo)" repos must be confirmed to exist. Guessing is not allowed, so we
record the API's own answer for all 911 — including 404s.

Usage
-----
    python scripts/repo911_verify_upstream.py            # fill gaps
    python scripts/repo911_verify_upstream.py --refresh  # re-query everything
    python scripts/repo911_verify_upstream.py --only 13,106,107,147,655,685
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "docs" / "repo911" / "MANIFEST.json"
OUT = ROOT / "docs" / "repo911" / "UPSTREAM.json"
ENV = ROOT / ".env"
API = "https://api.github.com/repos/"


def token() -> str:
    if not ENV.is_file():
        return ""
    for line in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line.startswith("GITHUB_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def get(url: str, tok: str, timeout: int = 25) -> tuple[int, dict, dict]:
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "oktimas-repo911-verifier",
        "X-GitHub-Api-Version": "2022-11-28",
        **({"Authorization": f"Bearer {tok}"} if tok else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace")), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        body = {}
        try:
            body = json.loads(exc.read().decode("utf-8", "replace"))
        except Exception:  # noqa: BLE001
            pass
        return exc.code, body, dict(exc.headers or {})
    except Exception as exc:  # noqa: BLE001 - network: record, never crash
        return 0, {"message": f"network error: {exc}"}, {}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--only", default="")
    args = ap.parse_args()

    rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
    cache: dict[str, dict] = {}
    if OUT.is_file():
        cache = json.loads(OUT.read_text(encoding="utf-8"))

    only = {int(x) for x in args.only.replace(" ", "").split(",") if x} if args.only else set()
    targets = [
        r for r in rows
        if (not only or r["number"] in only)
        and (args.refresh or str(r["number"]) not in cache)
    ]
    tok = token()
    print(f"token={'yes' if tok else 'NO'} targets={len(targets)} cached={len(cache)}")

    done = 0
    for idx, r in enumerate(targets, 1):
        status, body, headers = get(API + f"{r['owner']}/{r['repo']}", tok)
        remaining = headers.get("X-RateLimit-Remaining", "")
        record = {
            "number": r["number"],
            "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "http": status,
            "exists": status == 200,
            "full_name": body.get("full_name", ""),
            "html_url": body.get("html_url", r["url"]),
            "license_spdx": (body.get("license") or {}).get("spdx_id") or "",
            "license_name": (body.get("license") or {}).get("name") or "",
            "size_kb": body.get("size", 0),
            "default_branch": body.get("default_branch", ""),
            "archived": bool(body.get("archived")),
            "disabled": bool(body.get("disabled")),
            "fork": bool(body.get("fork")),
            "stars": body.get("stargazers_count", 0),
            "pushed_at": body.get("pushed_at", ""),
            "description": (body.get("description") or "")[:300],
            "topics": body.get("topics", [])[:12],
            "message": body.get("message", "") if status != 200 else "",
        }
        cache[str(r["number"])] = record
        done += 1

        if status == 403 and "rate limit" in record["message"].lower():
            print(f"  rate limited at #{r['number']}; sleeping 90s")
            time.sleep(90)
        if idx % 25 == 0 or idx == len(targets):
            OUT.write_text(json.dumps(cache, indent=1), encoding="utf-8")
            ok = sum(1 for v in cache.values() if v.get("exists"))
            print(f"  {idx}/{len(targets)} done · {ok} exists · rl={remaining} · last=#{r['number']}")
            time.sleep(0.4)

    OUT.write_text(json.dumps(cache, indent=1), encoding="utf-8")

    total = len(cache)
    exists = sum(1 for v in cache.values() if v.get("exists"))
    missing = sorted(int(k) for k, v in cache.items() if not v.get("exists"))
    licences: dict[str, int] = {}
    for v in cache.values():
        key = v.get("license_spdx") or ("NO-LICENSE-FILE" if v.get("exists") else "MISSING")
        licences[key] = licences.get(key, 0) + 1
    gb = sum(v.get("size_kb", 0) for v in cache.values()) / (1024 * 1024)
    print(f"verified={total} exists={exists} missing={len(missing)} upstream_total={gb:.1f} GB")
    print(f"missing numbers: {missing[:40]}")
    print("top licences:")
    for key, n in sorted(licences.items(), key=lambda kv: -kv[1])[:15]:
        print(f"  {key:22} {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Retry the 404 rows of list #920 on alternative hosts (GitLab / Inria / Bitbucket).

A GitHub 404 does not mean "no repo" — several rows of Hassan's list live on
GitLab or Inria (PETSc family, Scotch, Nektar++, SIESTA, NAMD, MUMPS...).  This
script asks the other hosts, records which one answers, and stores the canonical
upstream on the manifest row (`canonical_url`, `host`).  The original slug is
never rewritten, so the generated module/tool names stay stable.

    python scripts/retry_920_hosts.py --dry-run
    python scripts/retry_920_hosts.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
CHECK_FILE = ROOT / "repo_sync" / "state" / "http_check_920.json"
HOSTS = (
    "https://gitlab.com/{slug}",
    "https://gitlab.inria.fr/{slug}",
    "https://bitbucket.org/{slug}",
)
# Hosts removed on purpose: forge.nemo-ocean.eu answers 200 for ANY path (SPA
# catch-all), so it can never prove a repo exists — accepting it produced 31
# false positives on 2026-12-10. Only a host that 404s unknown paths may be used.
UA = "Mozilla/5.0 (compatible; OKTIMAS-repo-audit/1.0)"


def head(url: str, timeout: int = 15) -> int:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except Exception:  # noqa: BLE001
        return 0


def host_is_trustworthy(pattern: str) -> bool:
    """A host may only be used if it 404s a slug that cannot exist."""
    nonsense = "oktimas-audit-does-not-exist/oktimas-audit-does-not-exist"
    return head(pattern.format(slug=nonsense, repo="oktimas-audit-does-not-exist")) == 404


def probe(slug: str) -> dict:
    owner, _, repo = slug.partition("/")
    tried = []
    for pattern in HOSTS:
        if not host_is_trustworthy(pattern):
            tried.append((pattern.format(slug=slug, repo=repo), "host-not-trustworthy"))
            continue
        url = pattern.format(slug=slug, repo=repo)
        code = head(url)
        tried.append((url, code))
        if 200 <= code < 300:
            return {"slug": slug, "status": "found", "url": url, "http": code, "tried": tried}
    return {"slug": slug, "status": "not-found", "tried": tried}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    data = json.loads(CHECK_FILE.read_text(encoding="utf-8"))
    missing = [r for r in data["results"] if r["status"] == "missing"]
    print(f"rows to retry on other hosts: {len(missing)}")
    if args.dry_run:
        for row in missing[:10]:
            print("  PLAN", row["num"], row["slug"])
        return 0

    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(probe, row["slug"]): row for row in missing}
        for i, fut in enumerate(as_completed(futures), 1):
            row = futures[fut]
            item = fut.result()
            item["num"] = row["num"]
            results.append(item)
            print(f"[{i}/{len(missing)}] {item['status']:<10} {item['slug']} "
                  f"-> {item.get('url', '-')}", flush=True)

    found = [r for r in results if r["status"] == "found"]
    print(f"\nfound elsewhere: {len(found)} | still unresolved: {len(results) - len(found)}")

    manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}
    updated = 0
    for item in results:
        spec = by_slug.get(item["slug"].lower())
        if spec is None:
            continue
        if item["status"] == "found":
            spec["canonical_url"] = item["url"]
            spec["host"] = item["url"].split("/")[2]
            spec["link_status"] = "ok"
            spec["verify_note"] = f"found on {spec['host']} (GitHub 404)"
            updated += 1
        else:
            spec["link_status"] = "missing"
            spec["verify_note"] = "404 on GitHub + GitLab/Inria/Bitbucket — slug needs repair"
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    (ROOT / "repo_sync" / "state" / "host_retry_920.json").write_text(
        json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"manifest updated for {updated} rows; retry log written")
    return 0


if __name__ == "__main__":
    sys.exit(main())

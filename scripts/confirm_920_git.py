#!/usr/bin/env python3
"""Final, honest upstream check for list #920 rows that GitHub returned 404 for.

HTTP cannot verify GitLab (it redirects unknown paths to a sign-in page that
answers 200), so the only trustworthy check is the git protocol itself:
`git ls-remote --heads <url>`.  It is slow, so it runs only for the handful of
rows that still need it.

    python scripts/confirm_920_git.py --workers 3
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
CHECK_FILE = ROOT / "repo_sync" / "state" / "http_check_920.json"
OUT = ROOT / "repo_sync" / "state" / "git_confirm_920.json"

CANDIDATE_HOSTS = (
    "https://gitlab.com/{slug}.git",
    "https://gitlab.inria.fr/{slug}.git",
    "https://bitbucket.org/{slug}.git",
)


def ls_remote(url: str, timeout: int = 75) -> tuple[bool, str]:
    try:
        proc = subprocess.run(["git", "ls-remote", "--heads", url],
                              capture_output=True, text=True, timeout=timeout,
                              encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return False, "timeout"
    if proc.returncode == 0 and (proc.stdout or "").strip():
        return True, "ok"
    return False, ((proc.stderr or "").strip()[:200] or f"exit {proc.returncode}")


def probe(slug: str) -> dict:
    for pattern in CANDIDATE_HOSTS:
        url = pattern.format(slug=slug)
        ok, note = ls_remote(url)
        if ok:
            return {"slug": slug, "status": "confirmed", "url": url}
    return {"slug": slug, "status": "unresolved",
            "note": "git ls-remote failed on gitlab.com / gitlab.inria.fr / bitbucket"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--only-flags", default="q,,")
    args = ap.parse_args()

    data = json.loads(CHECK_FILE.read_text(encoding="utf-8"))
    todo = [r for r in data["results"] if r["status"] in ("missing", "error")]
    print(f"rows to confirm with git: {len(todo)}")

    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(probe, row["slug"]): row for row in todo}
        for i, fut in enumerate(as_completed(futures), 1):
            row = futures[fut]
            try:
                item = fut.result()
            except Exception as exc:  # noqa: BLE001
                item = {"slug": row["slug"], "status": "unresolved", "note": repr(exc)}
            item["num"] = row["num"]
            results.append(item)
            print(f"[{i}/{len(todo)}] {item['status']:<12} {item['slug']} "
                  f"{item.get('url', '')}", flush=True)

    confirmed = [r for r in results if r["status"] == "confirmed"]
    print(f"\nconfirmed: {len(confirmed)} | unresolved: {len(results) - len(confirmed)}")

    manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}
    for item in results:
        spec = by_slug.get(item["slug"].lower())
        if spec is None:
            continue
        if item["status"] == "confirmed":
            spec["canonical_url"] = item["url"]
            spec["host"] = item["url"].split("/")[2]
            spec["link_status"] = "ok"
            spec["verify_note"] = f"confirmed by git ls-remote on {spec['host']}"
        else:
            spec["link_status"] = "missing"
            spec["verify_note"] = "GitHub 404 + no git remote on GitLab/Inria/Bitbucket — slug needs repair"
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    OUT.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    print("manifest updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())

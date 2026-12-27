#!/usr/bin/env python3
"""Verify the `q`-flagged rows of Hassan's list #920 against the real upstream.

Rows flagged `q` are the ones the user marked "check karo" (or where he wrote a
corrected "no -> ..." URL).  This script asks the remote itself
(`git ls-remote --heads`) — no guessing, no API quota:

    ok            the URL resolves and has at least one branch
    not-found     GitHub/GitLab says the repo does not exist
    redirect      the remote answers but the canonical slug differs (recorded)
    error         network/auth problem, retry later (not a verdict about the repo)

Results go to `repo_sync/state/url_check_920.json` and the manifest rows get
`link_status` + `verify_note`.

    python scripts/verify_920_urls.py --dry-run
    python scripts/verify_920_urls.py --workers 2
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_920 as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
OUT = ROOT / "repo_sync" / "state" / "url_check_920.json"
GITLAB_OWNERS = {"petsc", "slepc", "scotch", "nektar", "gpaw", "libxc", "Remmina"}


def url_for(slug: str) -> str:
    owner = slug.split("/")[0]
    if owner in GITLAB_OWNERS:
        return f"https://gitlab.com/{slug}.git"
    return f"https://github.com/{slug}.git"


def check(slug: str, timeout: int = 60) -> dict:
    url = url_for(slug)
    try:
        proc = subprocess.run(["git", "ls-remote", "--heads", url],
                              capture_output=True, text=True, timeout=timeout,
                              encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return {"slug": slug, "url": url, "status": "error", "note": "timeout"}
    out = (proc.stdout or "")
    err = (proc.stderr or "")
    if proc.returncode == 0 and out.strip():
        branches = len([l for l in out.splitlines() if l.strip()])
        return {"slug": slug, "url": url, "status": "ok", "branches": branches}
    low = err.lower()
    if "not found" in low or "repository not found" in low or "does not exist" in low:
        return {"slug": slug, "url": url, "status": "not-found", "note": err.strip()[:200]}
    if "redirect" in low or "moved" in low:
        return {"slug": slug, "url": url, "status": "redirect", "note": err.strip()[:200]}
    return {"slug": slug, "url": url, "status": "error", "note": err.strip()[:200]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    rows = [r for r in ub.repo_rows() if r["flag"] == "q"]
    if args.limit:
        rows = rows[: args.limit]
    print(f"q-flagged rows: {len(rows)}")
    if args.dry_run:
        for row in rows[:10]:
            print("  PLAN", row["num"], row["slug"], url_for(row["slug"]))
        return 0

    results = []

    def _flush() -> None:
        """Write partial results so a crash never loses the checks done so far."""
        summary: dict[str, int] = {}
        for item in results:
            summary[item["status"]] = summary.get(item["status"], 0) + 1
        payload = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "summary": summary, "results": sorted(results, key=lambda r: r.get("num", 0))}
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(check, row["slug"]): row for row in rows}
        for i, fut in enumerate(as_completed(futures), 1):
            row = futures[fut]
            try:
                item = fut.result()
            except Exception as exc:  # noqa: BLE001
                item = {"slug": row["slug"], "url": url_for(row["slug"]),
                        "status": "error", "note": repr(exc)}
            item["num"] = row["num"]
            results.append(item)
            print(f"[{i}/{len(rows)}] {item['status']:<10} {item['slug']}", flush=True)
            if i % 10 == 0:
                _flush()

    summary: dict[str, int] = {}
    for item in results:
        summary[item["status"]] = summary.get(item["status"], 0) + 1
    payload = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "summary": summary, "results": sorted(results, key=lambda r: r["num"])}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print("summary:", summary)

    manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}
    changed = 0
    for item in results:
        spec = by_slug.get(item["slug"].lower())
        if spec is None:
            continue
        if item["status"] == "ok":
            spec["link_status"] = "ok"
            spec["verify_note"] = f"ls-remote ok ({item.get('branches', 0)} heads)"
            changed += 1
        elif item["status"] == "not-found":
            spec["link_status"] = "missing"
            spec["verify_note"] = "upstream not found: " + str(item.get("note", ""))[:120]
            changed += 1
        elif item["status"] == "redirect":
            spec["link_status"] = "redirect"
            spec["verify_note"] = str(item.get("note", ""))[:120]
            changed += 1
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    print(f"manifest link_status updated for {changed} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())

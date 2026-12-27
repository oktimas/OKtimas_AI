#!/usr/bin/env python3
"""HTTP existence check for every repo row of Hassan's list #920.

`git ls-remote` in this environment hangs for minutes per repo, while a plain
HTTP HEAD answers in under a second — so upstream identity is checked the cheap
way.  Nothing is guessed: a row is `ok` only on a 2xx, `missing` on a 404, and
`redirect` when GitHub/GitLab answers somewhere else (the canonical URL is kept).

    python scripts/verify_920_http.py --dry-run
    python scripts/verify_920_http.py --workers 8          # all 702 rows
    python scripts/verify_920_http.py --q-only             # only the q rows
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_920 as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
OUT = ROOT / "repo_sync" / "state" / "http_check_920.json"
GITLAB_OWNERS = {"petsc", "slepc", "scotch", "nektar", "gpaw", "libxc", "Remmina", "telemac"}
UA = "Mozilla/5.0 (compatible; OKTIMAS-repo-audit/1.0)"


def url_for(slug: str) -> str:
    owner = slug.split("/")[0]
    host = "gitlab.com" if owner in GITLAB_OWNERS else "github.com"
    return f"https://{host}/{slug}"


def check(slug: str, timeout: int = 15) -> dict:
    url = url_for(slug)
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            final = resp.geturl()
            status = resp.status
        if final.rstrip("/").lower() != url.rstrip("/").lower():
            return {"slug": slug, "url": url, "status": "redirect", "final_url": final}
        return {"slug": slug, "url": url, "status": "ok", "http": status}
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"slug": slug, "url": url, "status": "missing", "http": 404}
        return {"slug": slug, "url": url, "status": "error", "http": exc.code}
    except Exception as exc:  # noqa: BLE001 - timeouts/DNS/network are not a verdict
        return {"slug": slug, "url": url, "status": "error", "note": str(exc)[:160]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--q-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    rows = ub.repo_rows()
    if args.q_only:
        rows = [r for r in rows if r["flag"] == "q"]
    if args.limit:
        rows = rows[: args.limit]
    print(f"rows to check: {len(rows)}")
    if args.dry_run:
        for row in rows[:8]:
            print("  PLAN", row["num"], url_for(row["slug"]))
        return 0

    results: list[dict] = []

    def flush() -> None:
        summary: dict[str, int] = {}
        for item in results:
            summary[item["status"]] = summary.get(item["status"], 0) + 1
        payload = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "summary": summary,
                   "results": sorted(results, key=lambda r: r.get("num", 0))}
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
            item["flag"] = row["flag"]
            results.append(item)
            print(f"[{i}/{len(rows)}] {item['status']:<9} {item['slug']}", flush=True)
            if i % 20 == 0:
                flush()
    flush()

    summary: dict[str, int] = {}
    for item in results:
        summary[item["status"]] = summary.get(item["status"], 0) + 1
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
            spec["verify_note"] = "HTTP HEAD 200"
            changed += 1
        elif item["status"] == "missing":
            spec["link_status"] = "missing"
            spec["verify_note"] = "upstream 404 — slug needs repair"
            changed += 1
        elif item["status"] == "redirect":
            spec["link_status"] = "redirect"
            spec["verify_note"] = "redirects to " + str(item.get("final_url", ""))[:120]
            changed += 1
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    print(f"manifest link_status updated for {changed} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())

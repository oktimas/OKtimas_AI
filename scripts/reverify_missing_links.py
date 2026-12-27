#!/usr/bin/env python3
"""Re-verify manifest rows whose `link_status` is `missing` against live upstream.

Many `missing` labels are stale: an earlier rate-limited run, or a slug that was
repaired upstream since.  This script re-checks each target over HTTP, writes a
verdict ledger, and with `--apply` updates `brain/data/empire_specs.json` only
where a definitive verdict exists (2xx / 404).

Mirrorless rows (user-list flag `m`, official source lives off-GitHub) are
skipped: their `link_status: missing` is their contract
(`tests/test_empire_batch_650.py::test_mirrorless_rows_say_so`).

Usage:
    python scripts/reverify_missing_links.py                  # check only
    python scripts/reverify_missing_links.py --apply          # check + manifest
    python scripts/reverify_missing_links.py --statuses missing,unknown
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
STATE_DIR = ROOT / "repo_sync" / "state"
UA = "Mozilla/5.0 (compatible; OKTIMAS-repo-audit/1.0)"

GITLAB_OWNERS = {"petsc", "slepc", "scotch", "nektar", "gpaw", "libxc", "Remmina",
                 "siesta-project", "Molcas", "daltonproject", "namd", "palabos",
                 "funkwhale", "telemac"}


def _mirrorless() -> set:
    """Slugs whose list row is flag `m` (official source is not on GitHub)."""
    out: set = set()
    for modname in ("brain.user_batch_650", "brain.user_batch_948"):
        try:
            mod = __import__(modname, fromlist=["repo_rows"])
            for row in mod.repo_rows():
                if row.get("flag") == "m":
                    out.add(str(row.get("slug_lower", "")).lower())
        except Exception:
            continue
    return out


def url_for(row: dict) -> str:
    if row.get("canonical_url"):
        return str(row["canonical_url"])
    slug = str(row.get("slug", ""))
    owner = slug.split("/")[0]
    host = "gitlab.com" if owner in GITLAB_OWNERS else "github.com"
    return f"https://{host}/{slug}"


def _same_url(a: str, b: str) -> bool:
    return a.rstrip("/").lower() == b.rstrip("/").lower()


def _request(url: str, method: str, timeout: int) -> tuple[int, str]:
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.geturl()
    except urllib.error.HTTPError as exc:
        return exc.code, url


def check(row: dict, timeout: int = 15) -> dict:
    url = url_for(row)
    status, final = 0, url
    for attempt in range(3):
        try:
            status, final = _request(url, "HEAD", timeout)
        except Exception as exc:  # noqa: BLE001
            status, final = -1, str(exc)[:160]
            time.sleep(1 + attempt)
            continue
        if status in (403, 405, 429, 500, 502, 503, 504):
            try:
                status, final = _request(url, "GET", timeout)
            except Exception as exc:  # noqa: BLE001
                status, final = -1, str(exc)[:160]
        if status in (429, 503):
            time.sleep(2 + attempt * 2)
            continue
        break
    base = {"slug": row.get("slug"), "url": url, "http": status}
    if 200 <= status < 400 and isinstance(final, str) and final.startswith("http"):
        if _same_url(final, url):
            base.update(verdict="ok", final_url=url)
        else:
            base.update(verdict="redirect", final_url=final)
    elif status == 404:
        base.update(verdict="missing", final_url=None)
    else:
        base.update(verdict="error", note=str(final)[:160])
    return base


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--statuses", default="missing")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    want = {s.strip() for s in args.statuses.split(",") if s.strip()}
    manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    mirrorless = _mirrorless()
    targets = [r for r in manifest
               if str(r.get("link_status")) in want
               and str(r.get("slug", "")).lower() not in mirrorless]
    skipped_mirrorless = [r.get("slug") for r in manifest
                          if str(r.get("link_status")) in want
                          and str(r.get("slug", "")).lower() in mirrorless]
    if args.limit:
        targets = targets[: args.limit]
    print(f"targets: {len(targets)} (mirrorless skipped: {len(skipped_mirrorless)})",
          flush=True)

    results: list[dict] = []
    lock = threading.Lock()
    stamp = datetime.now().strftime("%Y%m%d")
    out = Path(args.out) if args.out else STATE_DIR / f"link_reverify_{stamp}.json"
    if not out.is_absolute():
        out = ROOT / out

    def flush() -> None:
        summary: dict[str, int] = {}
        for item in results:
            summary[item["verdict"]] = summary.get(item["verdict"], 0) + 1
        payload = {
            "updated": datetime.now().isoformat(timespec="seconds"),
            "statuses": sorted(want),
            "summary": summary,
            "mirrorless_skipped": sorted(str(s) for s in skipped_mirrorless),
            "results": sorted(results, key=lambda r: str(r.get("slug", "")).lower()),
        }
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, out)

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(check, row): row for row in targets}
        for i, fut in enumerate(as_completed(futures), 1):
            row = futures[fut]
            try:
                item = fut.result()
            except Exception as exc:  # noqa: BLE001
                item = {"slug": row.get("slug"), "url": url_for(row), "http": -1,
                        "verdict": "error", "note": repr(exc)[:160]}
            item["list_id"] = row.get("list_id")
            with lock:
                results.append(item)
            print(f"[{i}/{len(targets)}] {item['verdict']:<8} {item.get('slug')}",
                  flush=True)
            if i % 25 == 0:
                flush()
    flush()
    summary: dict[str, int] = {}
    for item in results:
        summary[item["verdict"]] = summary.get(item["verdict"], 0) + 1
    print("summary:", summary)
    print("ledger:", out.relative_to(ROOT) if out.is_relative_to(ROOT) else out)

    if not args.apply:
        return 0

    fresh = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug: dict[str, list[dict]] = {}
    for row in fresh:
        by_slug.setdefault(str(row.get("slug", "")).lower(), []).append(row)

    today = datetime.now().strftime("%Y-%m-%d")
    changed = 0
    for item in results:
        rows = by_slug.get(str(item.get("slug", "")).lower(), [])
        if not rows:
            continue
        verdict = item["verdict"]
        if verdict == "error":
            continue
        for row in rows:
            if verdict == "ok":
                row["link_status"] = "ok"
                row["verify_note"] = f"HTTP 200 reverified {today}"
                changed += 1
            elif verdict == "redirect":
                row["link_status"] = "redirect"
                row["canonical_url"] = item.get("final_url")
                row["verify_note"] = f"reverified {today}: redirects to {item.get('final_url')}"
                changed += 1
            elif verdict == "missing":
                row["link_status"] = "missing"
                row["verify_note"] = f"reverified 404 {today}"
                changed += 1

    if changed:
        backups = STATE_DIR / "backups"
        backups.mkdir(parents=True, exist_ok=True)
        backup = backups / f"empire_specs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        shutil.copy2(SPECS_FILE, backup)
        tmp = SPECS_FILE.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(fresh, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, SPECS_FILE)
        print(f"manifest updated: {changed} rows (backup: {backup.name})")
    else:
        print("nothing to apply")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

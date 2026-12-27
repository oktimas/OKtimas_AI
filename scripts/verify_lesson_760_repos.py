"""Verify every Batch 13 row against the GitHub API, then write the final list.

The pasted list is untrusted: it contains organisation URLs, sub-paths, renamed
repositories and repeats.  This script asks GitHub about each candidate and
records what actually exists — no guessing, no invented slugs.

Per row it stores: status (ok|not_found|error), full_name (canonical, after
redirects), license.spdx_id, archived, size, pushed_at, and `duplicate_of` when
two pasted rows resolve to the same repository.

The token is read from `.env` (`GITHUB_TOKEN=...`) or the environment and is
never printed.  Output is written incrementally, so an interrupted run resumes.

    python scripts/verify_lesson_760_repos.py --limit 25
    python scripts/verify_lesson_760_repos.py
    python scripts/verify_lesson_760_repos.py --write-list
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_760 as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_lesson_760_repos.json"
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_760.txt"
UA = {"User-Agent": "oktimas-batch13-verifier", "Accept": "application/vnd.github+json"}


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return os.environ.get("GITHUB_TOKEN", "")


TOKEN = _token()


def _headers() -> dict:
    head = dict(UA)
    if TOKEN:
        head["Authorization"] = "Bearer " + TOKEN
    return head


def _load() -> dict:
    try:
        rows = json.loads(OUT.read_text(encoding="utf-8"))
    except Exception:
        return {}
    if not isinstance(rows, list):
        return {}
    return {str(r.get("slug", "")).lower(): r for r in rows if isinstance(r, dict)}


def _save(rows: dict) -> None:
    ordered = [rows[k] for k in sorted(rows, key=lambda s: rows[s].get("order", 1 << 30))]
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(ordered, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, OUT)


def _get(slug: str) -> dict:
    url = "https://api.github.com/repos/" + slug
    req = urllib.request.Request(url, headers=_headers())
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                return {"status": "ok", "data": json.loads(resp.read().decode("utf-8"))}
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return {"status": "not_found"}
            if exc.code in (403, 429):
                reset = exc.headers.get("X-RateLimit-Reset")
                wait = 30
                if reset:
                    try:
                        wait = max(5, min(120, int(reset) - int(time.time()) + 2))
                    except ValueError:
                        pass
                print("  rate limited (%d) — sleeping %ds" % (exc.code, wait), flush=True)
                time.sleep(wait)
                continue
            return {"status": "error", "code": exc.code}
        except Exception as exc:  # network flake — retry
            if attempt == 3:
                return {"status": "error", "detail": str(exc)[:120]}
            time.sleep(2 + attempt * 2)
    return {"status": "error", "detail": "retries exhausted"}


def _write_list(rows: dict) -> int:
    """Final list: one row per verified repository, in paste order."""
    kept = [r for r in rows.values() if r.get("status") == "ok" and not r.get("duplicate_of")]
    kept.sort(key=lambda r: r.get("order", 1 << 30))
    lines = []
    for index, row in enumerate(kept, start=1):
        name = str(row.get("full_name") or row.get("slug") or "")
        lines.append("%d|%s" % (index, name))
    LIST_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote %s (%d rows)" % (LIST_FILE.name, len(lines)))
    return len(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--write-list", action="store_true")
    ap.add_argument("--force", action="store_true", help="re-check rows already marked ok")
    args = ap.parse_args()

    candidates = ub._raw_lines()
    seen_raw: dict = {}
    ordered: list = []
    for raw in candidates:
        key = raw.lower()
        if key in seen_raw:
            continue
        seen_raw[key] = True
        ordered.append(raw)

    rows = _load()
    todo = []
    for index, slug in enumerate(ordered):
        row = rows.get(slug.lower())
        if row and row.get("status") == "ok" and not args.force:
            row["order"] = index
            continue
        todo.append((index, slug))
    if args.limit:
        todo = todo[: args.limit]
    print("candidates %d · cached %d · to check %d"
          % (len(ordered), len(ordered) - len(todo), len(todo)), flush=True)

    started = time.time()
    for count, (index, slug) in enumerate(todo, start=1):
        result = _get(slug)
        row = {"slug": slug, "order": index, "status": result["status"]}
        data = result.get("data") or {}
        if result["status"] == "ok":
            lic = data.get("license") or {}
            row.update({
                "full_name": data.get("full_name", slug),
                "license": lic.get("spdx_id") or "unverified",
                "license_name": lic.get("name") or "",
                "archived": bool(data.get("archived")),
                "size_kb": data.get("size"),
                "stars": data.get("stargazers_count"),
                "pushed_at": data.get("pushed_at"),
                "homepage": data.get("homepage") or "",
                "description": (data.get("description") or "")[:300],
            })
        else:
            row["detail"] = result.get("detail") or ("HTTP %s" % result.get("code", ""))
        rows[slug.lower()] = row
        if count % 25 == 0:
            _save(rows)
            print("  %d/%d checked (%.0fs)" % (count, len(todo), time.time() - started), flush=True)
        time.sleep(0.05)
    _save(rows)

    # duplicate detection on the canonical name, first paste row wins
    first_seen: dict = {}
    for row in sorted(rows.values(), key=lambda r: r.get("order", 1 << 30)):
        if row.get("status") != "ok":
            continue
        full = str(row.get("full_name") or "").lower()
        if not full:
            continue
        if full in first_seen and first_seen[full] != row["slug"].lower():
            row["duplicate_of"] = first_seen[full]
        else:
            first_seen.setdefault(full, row["slug"].lower())
    _save(rows)

    ok = sum(1 for r in rows.values() if r.get("status") == "ok")
    missing = sum(1 for r in rows.values() if r.get("status") == "not_found")
    errors = sum(1 for r in rows.values() if r.get("status") == "error")
    dupes = sum(1 for r in rows.values() if r.get("duplicate_of"))
    print("ok %d · not_found %d · error %d · duplicates %d" % (ok, missing, errors, dupes))
    if errors:
        print("re-run to retry the error rows")
    if args.write_list:
        _write_list(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())

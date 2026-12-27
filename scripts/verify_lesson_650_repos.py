"""Verify every repo of Hassan's 650 list against GitHub (resumable).

For each row this records real, checkable facts — never a guess:

    exists        GitHub answered 200 (else 404 / error text)
    full_name     canonical owner/repo GitHub reports (catches renames + typos)
    license       SPDX id from GitHub, or NOASSERTION / unverified
    archived      upstream read-only?
    size_kb       GitHub repo size (shallow clone estimate)
    language      primary language
    default_branch / pushed_at / stars

Output: `brain/data/empire_lesson_650_github.json`
        `brain/data/empire_lesson_650_github_issues.txt` (rows that need a human)

    python scripts/verify_lesson_650_repos.py --limit 20
    python scripts/verify_lesson_650_repos.py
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

from brain import user_batch_650 as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_lesson_650_github.json"
ISSUES = ROOT / "brain" / "data" / "empire_lesson_650_github_issues.txt"


def _token() -> str:
    token = (os.environ.get("GITHUB_TOKEN") or "").strip()
    if token:
        return token
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
HEAD = {"User-Agent": "oktimas-verify", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN


def load() -> dict:
    try:
        data = json.loads(OUT.read_text(encoding="utf-8"))
        return {str(k).lower(): v for k, v in data.items()} if isinstance(data, dict) else {}
    except Exception:
        return {}


def save(cache: dict) -> None:
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(cache, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    os.replace(tmp, OUT)


def fetch(slug: str) -> dict:
    req = urllib.request.Request("https://api.github.com/repos/" + slug, headers=HEAD)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
        lic = data.get("license") or {}
        return {
            "slug": slug,
            "status": 200,
            "exists": True,
            "full_name": data.get("full_name", ""),
            "license": lic.get("spdx_id") or "NOASSERTION",
            "license_name": lic.get("name") or "",
            "archived": bool(data.get("archived")),
            "disabled": bool(data.get("disabled")),
            "fork": bool(data.get("fork")),
            "size_kb": int(data.get("size") or 0),
            "language": data.get("language") or "",
            "default_branch": data.get("default_branch") or "",
            "stars": int(data.get("stargazers_count") or 0),
            "pushed_at": data.get("pushed_at") or "",
            "html_url": data.get("html_url") or "",
        }
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", "replace")[:200]
        except Exception:
            pass
        return {"slug": slug, "status": int(exc.code), "exists": False, "error": body,
                "checked": True}
    except Exception as exc:  # noqa: BLE001
        return {"slug": slug, "status": 0, "exists": False,
                "error": "%s: %s" % (type(exc).__name__, exc)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    cache = load()
    rows = ub.repo_rows()
    done = 0
    for row in rows:
        key = row["slug_lower"]
        if not args.force and key in cache and cache[key].get("status") in (200, 404, 451, 403):
            continue
        if args.limit and done >= args.limit:
            break
        cache[key] = fetch(row["slug"])
        cache[key]["num"] = row["num"]
        cache[key]["user_flag"] = row["flag"]
        done += 1
        if done % 20 == 0:
            save(cache)
            print("verified %d (%s)" % (done, row["slug"]), flush=True)
        time.sleep(0.12)
    save(cache)

    problems = []
    ok = 0
    for row in rows:
        entry = cache.get(row["slug_lower"], {})
        if entry.get("status") == 200:
            ok += 1
            full = str(entry.get("full_name", ""))
            if full and full.lower() != row["slug"].lower():
                problems.append("%3d  RENAMED  listed=%s  github=%s" % (row["num"], row["slug"], full))
        else:
            problems.append("%3d  MISSING  %s  (status %s)" % (row["num"], row["slug"], entry.get("status")))
    ISSUES.write_text("\n".join(problems) + "\n", encoding="utf-8")
    print("verified %d rows · ok %d · problems %d · token=%s" % (
        len(rows), ok, len(problems), "yes" if TOKEN else "no"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

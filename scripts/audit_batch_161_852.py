"""Measure the 692-repo batch #161-#852 before cloning or integrating anything.

For every repo this records, from the GitHub API (authoritative) plus disk state:
  * exists / archived / default branch / pushed_at / language
  * size_kb  (GitHub's reported repo size — rough, but the only pre-clone number)
  * license spdx id + name (GitHub API) — the licence gate input
  * clone state on D:\\OKTIMAS_REPOS (present? bytes? commit?)

No guessing: an unreachable repo stays `missing` and is reported, never invented.
The GitHub token is read from .env and never printed.

Output: brain/data/empire_batch_161_852_audit.json
Usage:
    python scripts/audit_batch_161_852.py            # full sweep (692 lookups)
    python scripts/audit_batch_161_852.py --limit 20  # quick sample
    python scripts/audit_batch_161_852.py --report    # disk-only, no network
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_161_852 as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_batch_161_852_audit.json"
CLONE_ROOT = Path(os.environ.get("OKTIMAS_REPO_ROOT", r"D:\OKTIMAS_REPOS"))
UA = {"User-Agent": "oktimas-batch-audit", "Accept": "application/vnd.github+json"}


def _token() -> str:
    env = ROOT / ".env"
    try:
        for line in env.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return os.environ.get("GITHUB_TOKEN", "")


TOKEN = _token()


def _headers() -> dict:
    h = dict(UA)
    if TOKEN:
        h["Authorization"] = "Bearer " + TOKEN
    return h


def _dir_name(slug: str) -> str:
    safe = slug.replace("/", "__")
    import re
    return re.sub(r"[^A-Za-z0-9._-]", "_", safe)[:120]


def clone_state(slug: str) -> dict:
    path = CLONE_ROOT / _dir_name(slug)
    if not path.is_dir():
        return {"cloned": False}
    total = 0
    for item in path.rglob("*"):
        try:
            if item.is_file():
                total += item.stat().st_size
        except OSError:
            continue
    commit = ""
    try:
        out = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                             capture_output=True, text=True, timeout=20)
        if out.returncode == 0:
            commit = out.stdout.strip()
    except Exception:
        pass
    return {"cloned": True, "path": str(path), "bytes": total, "commit": commit}


def fetch_repo(slug: str, timeout: int = 25) -> dict:
    url = "https://api.github.com/repos/" + slug
    req = urllib.request.Request(url, headers=_headers())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        return {"ok": False, "http": exc.code, "error": "http %s" % exc.code}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}
    license_obj = data.get("license") or {}
    return {
        "ok": True,
        "full_name": data.get("full_name", slug),
        "default_branch": data.get("default_branch", ""),
        "size_kb": int(data.get("size") or 0),
        "archived": bool(data.get("archived")),
        "disabled": bool(data.get("disabled")),
        "language": data.get("language") or "",
        "pushed_at": data.get("pushed_at") or "",
        "license_spdx": (license_obj.get("spdx_id") or ""),
        "license_name": (license_obj.get("name") or ""),
        "html_url": data.get("html_url", ""),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Measure batch #161-#852 (size/licence/clone)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--report", action="store_true", help="disk state only, no network")
    ap.add_argument("--sleep", type=float, default=0.0)
    args = ap.parse_args(argv)

    rows = ub.rows()
    if args.limit:
        rows = rows[: args.limit]

    previous = {}
    if OUT.is_file():
        try:
            for row in json.loads(OUT.read_text(encoding="utf-8")):
                previous[str(row.get("slug", "")).lower()] = row
        except Exception:
            previous = {}

    results = []
    for index, row in enumerate(rows, 1):
        slug = row["slug"]
        record = dict(row)
        record["clone"] = clone_state(slug)
        if args.report:
            record["api"] = previous.get(slug.lower(), {}).get("api", {})
        else:
            record["api"] = fetch_repo(slug)
            if args.sleep:
                time.sleep(args.sleep)
        results.append(record)
        api = record["api"]
        state = "ok" if api.get("ok") else api.get("error", "?")
        print("[%3d/%3d] %-58s %-8s %8s KB %s"
              % (index, len(rows), slug, state, api.get("size_kb", 0),
                 "cloned" if record["clone"].get("cloned") else ""), flush=True)

    if args.limit and OUT.is_file():
        merged = dict(previous)
        for record in results:
            merged[str(record["slug"]).lower()] = record
        results = list(merged.values())
        results.sort(key=lambda r: int(r.get("num") or 0))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, OUT)

    missing = [r for r in results if not r["api"].get("ok")]
    total_kb = sum(int(r["api"].get("size_kb") or 0) for r in results if r["api"].get("ok"))
    cloned = sum(1 for r in results if r["clone"].get("cloned"))
    print("\nmeasured=%d missing=%d cloned_on_disk=%d total_reported_size=%.1f GB"
          % (len(results), len(missing), cloned, total_kb / 1024 / 1024))
    if missing:
        print("missing (honest, not invented):")
        for row in missing[:25]:
            print("  #%s %-58s %s" % (row["num"], row["slug"], row["api"].get("error", "")))
        if len(missing) > 25:
            print("  ... %d more" % (len(missing) - 25))
    print("written:", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

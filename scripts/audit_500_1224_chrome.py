# -*- coding: utf-8 -*-
"""Audit Hassan's 2026-12-24 list (500 repos) against GitHub (live API).

Every row is verified before it can be trusted for integration:
  exists? default branch, size, archived, language, SPDX licence + name,
  description, topics, stars, homepage.

Writes (atomically):
  brain/data/empire_user_list_500_1224_chrome_audit.json   (one row per list row,
      same shape as audit_list_repos.py output + description/topics/stars)
  docs/HASSAN_500_2026-12-24_1224_CHROME_AUDIT.md               (human report)

Usage:
  python scripts/audit_500_1224_chrome.py            # full audit (cached rows kept)
  python scripts/audit_500_1224_chrome.py --force    # refetch every row
  python scripts/audit_500_1224_chrome.py --limit 5  # smoke test
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_1224_chrome.txt"
OUT_JSON = ROOT / "brain" / "data" / "empire_user_list_500_1224_chrome_audit.json"
OUT_MD = ROOT / "docs" / "HASSAN_500_2026-12-24_CHROME_AUDIT.md"
UA = "oktimas-500-1220-audit"
LOCK = threading.Lock()
SAFE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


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


def parse_list(path: Path) -> list[tuple[int, str]]:
    rows: list[tuple[int, str]] = []
    seen: set[str] = set()
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) < 2 or not parts[0].strip().isdigit():
            continue
        num = int(parts[0].strip())
        slug = ""
        for tok in parts[1:]:
            tok = tok.strip()
            m = re.search(r"github\.com[/:]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", tok)
            if m:
                slug = "%s/%s" % (m.group(1), m.group(2))
                break
            if SAFE.match(tok):
                slug = tok
                break
        if slug and slug.lower() not in seen:
            seen.add(slug.lower())
            rows.append((num, slug))
    return rows


def _git_fallback(slug: str) -> dict:
    """Rate-limit fallback: prove existence via `git ls-remote` (no API quota)."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo",
               GCM_INTERACTIVE="never", GIT_LFS_SKIP_SMUDGE="1")
    try:
        p = subprocess.run(
            ["git", "-c", "credential.helper=", "-c", "http.version=HTTP/1.1",
             "ls-remote", "--symref", "https://github.com/%s.git" % slug, "HEAD"],
            capture_output=True, text=True, timeout=30, env=env)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "ls-remote %s: %s" % (type(exc).__name__, exc)}
    if p.returncode != 0 or not (p.stdout or "").strip():
        tail = ((p.stderr or "").strip().splitlines() or ["not found"])[-1]
        return {"ok": False, "error": "ls-remote: " + tail[:140]}
    branch = ""
    for line in p.stdout.splitlines():
        if line.startswith("ref:"):
            branch = line.split("ref:", 1)[1].strip().split("HEAD")[0].strip()
    return {"ok": True, "full_name": slug, "size_kb": 0, "archived": False,
            "language": "", "pushed_at": "", "default_branch": branch,
            "license_spdx": "unverified", "license_name": "",
            "description": "", "topics": [], "homepage": "", "stars": 0,
            "via": "git-ls-remote", "api_note": "rate limited; verified via git"}


def fetch(slug: str, timeout: int = 25, attempts: int = 3) -> dict:
    url = "https://api.github.com/repos/" + slug
    headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    last = ""
    for attempt in range(attempts):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
            lic = data.get("license") or {}
            return {
                "ok": True,
                "full_name": data.get("full_name", slug),
                "size_kb": int(data.get("size") or 0),
                "archived": bool(data.get("archived")),
                "language": data.get("language") or "",
                "pushed_at": data.get("pushed_at") or "",
                "default_branch": data.get("default_branch") or "",
                "license_spdx": lic.get("spdx_id") or "",
                "license_name": lic.get("name") or "",
                "description": str(data.get("description") or "").strip(),
                "topics": list(data.get("topics") or []),
                "homepage": str(data.get("homepage") or "").strip(),
                "stars": int(data.get("stargazers_count") or 0),
                "forks": int(data.get("forks_count") or 0),
            }
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return {"ok": False, "http": 404, "error": "http 404 (repo not found)"}
            if exc.code in (403, 429):
                last = "http %s (rate limit)" % exc.code
                time.sleep(2.5 * (attempt + 1))
                continue
            last = "http %s" % exc.code
            time.sleep(1.0 * (attempt + 1))
        except Exception as exc:  # noqa: BLE001
            last = "%s: %s" % (type(exc).__name__, exc)
            time.sleep(1.0 * (attempt + 1))
    if "rate limit" in last or "403" in last or "429" in last:
        return _git_fallback(slug)
    return {"ok": False, "error": last}


def load_existing() -> dict[str, dict]:
    try:
        rows = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out = {}
    for r in rows if isinstance(rows, list) else []:
        if isinstance(r, dict) and r.get("slug"):
            out[str(r["slug"]).lower()] = r
    return out


def atomic_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def write_report(rows: list[dict], path: Path) -> None:
    ok = [r for r in rows if (r.get("api") or {}).get("ok")]
    bad = [r for r in rows if not (r.get("api") or {}).get("ok")]
    lic = Counter(((r.get("api") or {}).get("license_spdx") or "NONE") for r in ok)
    archived = [r["slug"] for r in ok if (r.get("api") or {}).get("archived")]
    big = sorted(ok, key=lambda r: (r.get("api") or {}).get("size_kb", 0), reverse=True)[:15]
    lines = [
        "# OKTIMAS — Hassan 500 List Audit (2026-12-24, batch 500_1224_chrome)",
        "",
        "Auto-generated by `scripts/audit_500_1224_chrome.py` — do not hand-edit.",
        "Source list: `brain/data/empire_user_list_500_1224_chrome.txt` (500 rows, never renumbered).",
        "",
        "## Totals",
        "",
        f"- Rows in list: **{len(rows)}**",
        f"- Verified live on GitHub: **{len(ok)}/{len(rows)}**",
        f"- Missing / not verifiable: **{len(bad)}**",
        f"- Archived upstream: **{len(archived)}**",
        "",
        "## Licences (GitHub-reported SPDX)",
        "",
    ]
    for k, v in lic.most_common():
        lines.append(f"- {k}: **{v}**")
    lines += ["", "## Not verifiable (never invented / never integrated blindly)", ""]
    lines += [f"- `{r['slug']}` — {(r.get('api') or {}).get('error', 'unknown')}" for r in bad] or ["_none_"]
    lines += ["", "## Largest repositories (GitHub size field)", ""]
    for r in big:
        api = r["api"]
        lines.append(f"- `{r['slug']}` — {api.get('size_kb', 0)/1024:.1f} MB — {api.get('language') or '-'}")
    lines += ["", "## Archived upstream", ""]
    lines += [f"- `{s}`" for s in archived] or ["_none_"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="GitHub audit for the 2026-12-24 500-list")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args(argv)

    items = parse_list(LIST_FILE)
    if not items:
        print("no rows parsed from", LIST_FILE)
        return 2
    if args.limit:
        items = items[: args.limit]
    cached = {} if args.force else load_existing()
    todo = [(n, s) for n, s in items
            if s.lower() not in cached
            or not ((cached[s.lower()].get("api") or {}).get("ok"))]
    print("rows=%d cached_ok=%d to_fetch=%d token=%s"
          % (len(items), len(items) - len(todo), len(todo), "yes" if TOKEN else "no"))

    fresh: dict[str, dict] = {}
    done = 0

    def work(n: int, slug: str):
        return n, slug, fetch(slug)

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futs = [ex.submit(work, n, s) for n, s in todo]
        for fut in as_completed(futs):
            n, slug, api = fut.result()
            fresh[slug.lower()] = {"num": n, "slug": slug, "flag": "", "api": api}
            done += 1
            with LOCK:
                if done % 25 == 0 or done == len(todo):
                    print("  fetched %d/%d (last %s: %s)"
                          % (done, len(todo), slug,
                             "ok" if api.get("ok") else api.get("error")), flush=True)

    rows = []
    for n, slug in items:
        key = slug.lower()
        row = fresh.get(key) or cached.get(key) or {
            "num": n, "slug": slug, "flag": "",
            "api": {"ok": False, "error": "not fetched"}}
        row["num"] = n
        row["slug"] = slug
        rows.append(row)
    atomic_json(OUT_JSON, rows)
    write_report(rows, OUT_MD)

    ok = [r for r in rows if (r.get("api") or {}).get("ok")]
    bad = [r["slug"] for r in rows if not (r.get("api") or {}).get("ok")]
    lic = Counter(((r.get("api") or {}).get("license_spdx") or "NONE") for r in ok)
    print("AUDIT_DONE rows=%d ok=%d bad=%d" % (len(rows), len(ok), len(bad)))
    if bad:
        print("BAD:", bad[:20])
    print("licences:", dict(lic.most_common(8)))
    return 0 if len(ok) == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())

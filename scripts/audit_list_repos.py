"""Verify any user list against GitHub: exists? licence? size? archived?

Why this exists: several lists Hassan gave contain rows that do not exist on
GitHub (wishlist/demo names like `openai/demo-apps`).  Integrating a repo that
does not exist would be completion-theatre, so every row is checked first.

For each slug it records, from the GitHub API (authoritative):
    ok / http status, default branch, reported size_kb, archived, language,
    pushed_at, license spdx id + name

Output: brain/data/<list>_audit.json  (e.g. empire_user_list_650e_audit.json)

Usage:
    python scripts/audit_list_repos.py --list brain/data/empire_user_list_650e.txt
    python scripts/audit_list_repos.py --list <file> --limit 20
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
UA = {"User-Agent": "oktimas-list-audit", "Accept": "application/vnd.github+json"}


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


def headers() -> dict:
    h = dict(UA)
    if TOKEN:
        h["Authorization"] = "Bearer " + TOKEN
    return h


def parse_list(path: Path) -> list:
    import re
    rows = []
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return rows
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = re.split(r"\t+|\|", line)
        slug = ""
        for part in parts:
            token = part.strip()
            m = re.search(r"github\.com[/:]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", token)
            if m:
                slug = "%s/%s" % (m.group(1), m.group(2))
                break
            if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", token):
                slug = token
                break
        if slug:
            raw_num = parts[0].strip()
            rows.append({"num": int(raw_num) if raw_num.isdigit() else None,
                         "slug": slug, "flag": "q" if "q" in line.lower().split("|")[-1:] else ""})
    return rows


def fetch_via_git(slug: str, timeout: int = 30) -> dict:
    """Fallback existence check with `git ls-remote` (no API rate limit).

    GitHub's REST API answers 403 once the hourly quota is spent, but git over
    HTTPS is not rate limited.  ls-remote proves the repo exists and gives the
    HEAD ref; licence/size stay unknown (reported honestly as such).
    """
    import subprocess
    env = dict(os.environ)
    env.update({"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
                "GCM_INTERACTIVE": "never", "GIT_CONFIG_NOSYSTEM": "1"})
    try:
        proc = subprocess.run(
            ["git", "-c", "credential.helper=", "ls-remote", "--symref",
             "https://github.com/%s.git" % slug, "HEAD"],
            capture_output=True, text=True, timeout=timeout, env=env)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "ls-remote %s: %s" % (type(exc).__name__, exc)}
    if proc.returncode != 0 or not (proc.stdout or "").strip():
        return {"ok": False, "error": "not found (ls-remote)"}
    branch = ""
    for line in proc.stdout.splitlines():
        if line.startswith("ref:"):
            branch = line.split("ref:", 1)[1].strip().split("HEAD")[0].strip()
    return {"ok": True, "full_name": slug, "size_kb": 0, "archived": False,
            "language": "", "pushed_at": "", "default_branch": branch,
            "license_spdx": "unverified", "license_name": "",
            "via": "git-ls-remote"}


def fetch(slug: str, timeout: int = 25) -> dict:
    req = urllib.request.Request("https://api.github.com/repos/" + slug, headers=headers())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 429):
            fallback = fetch_via_git(slug)
            fallback.setdefault("api_note", "rate limited; verified via git")
            return fallback
        return {"ok": False, "http": exc.code, "error": "http %s" % exc.code}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}
    lic = data.get("license") or {}
    return {"ok": True, "full_name": data.get("full_name", slug),
            "size_kb": int(data.get("size") or 0),
            "archived": bool(data.get("archived")),
            "language": data.get("language") or "",
            "pushed_at": data.get("pushed_at") or "",
            "default_branch": data.get("default_branch") or "",
            "license_spdx": lic.get("spdx_id") or "",
            "license_name": lic.get("name") or ""}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Verify a user list against GitHub")
    ap.add_argument("--list", required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)

    src = Path(args.list)
    rows = parse_list(src)
    if args.limit:
        rows = rows[: args.limit]
    if not rows:
        print("no rows parsed")
        return 2

    out = Path(args.out) if args.out else (ROOT / "brain" / "data" / (src.stem + "_audit.json"))
    previous = {}
    if out.is_file():
        try:
            for r in json.loads(out.read_text(encoding="utf-8")):
                previous[str(r.get("slug", "")).lower()] = r
        except Exception:
            previous = {}

    results = []
    for i, row in enumerate(rows, 1):
        rec = dict(row)
        prior = previous.get(row["slug"].lower(), {})
        # reuse a previous successful answer, retry only what failed
        rec["api"] = prior.get("api") if prior.get("api", {}).get("ok") else fetch(row["slug"])
        results.append(rec)
        api = rec["api"]
        print("[%3d/%3d] %-52s %-10s %8s KB %s"
              % (i, len(rows), row["slug"],
                 "ok" if api.get("ok") else api.get("error", "?"),
                 api.get("size_kb", 0), api.get("license_spdx", "")), flush=True)

    if args.limit:
        merged = dict(previous)
        for r in results:
            merged[r["slug"].lower()] = r
        results = sorted(merged.values(), key=lambda r: (r.get("num") is None, r.get("num") or 0))

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = [r for r in results if r["api"].get("ok")]
    missing = [r for r in results if not r["api"].get("ok")]
    total_gb = sum(r["api"].get("size_kb", 0) for r in ok) / 1024 / 1024
    print("\nverified=%d exists=%d missing=%d total_reported=%.1f GB"
          % (len(results), len(ok), len(missing), total_gb))
    if missing:
        print("missing (honest — never integrated blindly):")
        for r in missing[:20]:
            print("  #%s %-50s %s" % (r.get("num"), r["slug"], r["api"].get("error", "")))
        if len(missing) > 20:
            print("  ... %d more" % (len(missing) - 20))
    print("written:", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

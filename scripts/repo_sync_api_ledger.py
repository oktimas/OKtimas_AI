#!/usr/bin/env python3
"""Verified upstream ledger for every not-yet-cloned repo of Hassan's 948 list.

When the disks are full (D: 100%, F: USB at ~0.1 MB/s) we cannot clone, but we
can still record **verified upstream truth** from the GitHub API: canonical
slug, licence (SPDX), repo size, default branch, HEAD commit sha, archived flag
and last push.  That is what the integration ledger needs; the clone itself can
be replayed later byte-for-byte from this ledger.

Reads : repo_sync/targets/missing_948.json   (num + slug)
Writes: repo_sync/state/upstream_ledger.json (resumable)
        repo_sync/UPSTREAM_LEDGER.md         (human report)

    python scripts/repo_sync_api_ledger.py --limit 50
    python scripts/repo_sync_api_ledger.py            # all remaining
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = ROOT / "repo_sync" / "targets" / "missing_948.json"
STATE = ROOT / "repo_sync" / "state" / "upstream_ledger.json"
REPORT = ROOT / "repo_sync" / "UPSTREAM_LEDGER.md"


def token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            s = line.strip()
            if s.startswith("GITHUB_TOKEN="):
                return s.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return ""


TOKEN = token()
HEADERS = {"User-Agent": "oktimas-repo-ledger", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEADERS["Authorization"] = "Bearer " + TOKEN


def get(url: str) -> tuple[int, dict, dict]:
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace")), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, {}, dict(exc.headers or {})
    except Exception as exc:  # network hiccup
        return 0, {"error": str(exc)}, {}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sleep", type=float, default=0.35)
    args = ap.parse_args(argv)

    targets = json.loads(TARGETS.read_text(encoding="utf-8"))
    state = {"updated": None, "count": 0, "repos": {}}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
        except ValueError:
            pass
    repos = state.setdefault("repos", {})
    print(f"[ledger] targets={len(targets)} already recorded={len(repos)} token={'yes' if TOKEN else 'no'}")

    done = 0
    for row in targets:
        key = row["slug"].lower()
        if key in repos and repos[key].get("status") == "ok":
            continue
        if args.limit and done >= args.limit:
            break

        code, data, headers = get("https://api.github.com/repos/" + row["slug"])
        if code == 403 and headers.get("X-RateLimit-Remaining") == "0":
            reset = int(headers.get("X-RateLimit-Reset", time.time() + 60))
            wait = max(15, min(900, reset - int(time.time()) + 5))
            print(f"[ledger] rate limited — sleeping {wait}s")
            time.sleep(wait)
            continue

        entry = {"num": row["num"], "slug": data.get("full_name") or row["slug"]}
        if code == 200:
            lic = (data.get("license") or {}).get("spdx_id") or "NOASSERTION"
            entry.update({
                "status": "ok",
                "url": data.get("html_url"),
                "license": lic,
                "license_name": (data.get("license") or {}).get("name"),
                "default_branch": data.get("default_branch"),
                "size_kb": data.get("size"),
                "archived": bool(data.get("archived")),
                "pushed_at": data.get("pushed_at"),
                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            })
            branch = data.get("default_branch") or "HEAD"
            ccode, cdata, _ = get(f"https://api.github.com/repos/{row['slug']}/commits/{branch}")
            if ccode == 200:
                entry["head"] = cdata.get("sha", "")
                entry["head_date"] = ((cdata.get("commit") or {}).get("committer") or {}).get("date")
            else:
                entry["head"] = ""
            done += 1
        elif code == 404:
            entry.update({"status": "not_found", "checked_at":
                          datetime.now(timezone.utc).isoformat(timespec="seconds")})
        else:
            entry.update({"status": f"http_{code}", "detail": str(data)[:200]})

        repos[key] = entry
        if done and done % 10 == 0:
            print(f"[ledger] +{done} ... {entry['slug']}")
            state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            state["count"] = len(repos)
            STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        time.sleep(args.sleep)

    state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    state["count"] = len(repos)
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")

    ok = {k: v for k, v in repos.items() if v.get("status") == "ok"}
    bad = {k: v for k, v in repos.items() if v.get("status") != "ok"}
    total_kb = sum(int(v.get("size_kb") or 0) for v in ok.values())
    lines = [
        "# OKTIMAS — Upstream Ledger (948 list, not-yet-cloned repos)",
        "",
        "GitHub API se verified: canonical slug, licence, size, default branch,",
        "HEAD commit. Clone baad me isi ledger se replay ho sakta hai.",
        "",
        f"- Recorded: **{len(repos)}** | verified ok: **{len(ok)}** | problems: **{len(bad)}**",
        f"- Upstream size (sum, KB): **{total_kb}** (~{total_kb / 1_048_576:.2f} GB)",
        f"- Updated: `{state['updated']}`",
        "",
        "| # | repo | licence | size (MB) | HEAD | pushed |",
        "|---|---|---|---|---|---|",
    ]
    for v in sorted(ok.values(), key=lambda x: int(x.get("num") or 0)):
        lines.append(
            f"| {v.get('num')} | `{v.get('slug')}` | {v.get('license')} | "
            f"{(int(v.get('size_kb') or 0) / 1024):.1f} | `{str(v.get('head'))[:10]}` | "
            f"{str(v.get('pushed_at'))[:10]} |"
        )
    if bad:
        lines += ["", "## Problems", ""]
        lines += [f"- `{v.get('slug')}` — {v.get('status')}" for v in bad.values()]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[ledger] ok={len(ok)} problems={len(bad)} total={len(repos)} -> {REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

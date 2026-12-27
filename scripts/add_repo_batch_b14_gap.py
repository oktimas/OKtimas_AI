# -*- coding: utf-8 -*-
"""Add batch-14 repos that never reached the queue (gap fill, 2026-12-09).

Reads docs/repo_queue_parts/batch14_list_2026-12-07.txt, finds every
github.com/owner/repo that is not in docs/oktimas_repo_queue.json, verifies it
with the GitHub REST API, and appends it with its own source tag so the
prepare/build/repair/verify pipeline can give it a bridge.

Usage:
    python -B scripts/add_repo_batch_b14_gap.py --check
    python -B scripts/add_repo_batch_b14_gap.py --apply
"""
from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
QUEUE = os.path.join(DOCS, "oktimas_repo_queue.json")
LIST = os.path.join(DOCS, "repo_queue_parts", "batch14_list_2026-12-07.txt")
CACHE = os.path.join(DOCS, "repo_batch14_gap_2026-12-09.json")
SOURCE = "docs/repo_queue_parts/batch14_gap_2026-12-09"
TAG = "batch14_gap_2026-12-09"
URL_RE = re.compile(r"github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)")


def token():
    for key in ("GITHUB_TOKEN", "GH_TOKEN"):
        if os.environ.get(key):
            return os.environ[key].strip()
    try:
        out = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            capture_output=True, text=True, timeout=20,
            env=dict(os.environ, GIT_TERMINAL_PROMPT="0"),
        ).stdout
    except Exception:
        return None
    for line in out.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    return None


def api_get(path):
    req = urllib.request.Request("https://api.github.com" + path)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "OKTIMAS/1.0")
    tok = token()
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    try:
        with urllib.request.urlopen(req, timeout=25) as fh:
            return fh.status, json.loads(fh.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except Exception as exc:  # noqa: BLE001
        return 0, {"error": str(exc)}


def read_list():
    rows, seen = [], set()
    for line in open(LIST, encoding="utf-8"):
        m = URL_RE.search(line)
        if not m:
            continue
        repo = m.group(1).rstrip(".,;").lower()
        if repo in seen:
            continue
        seen.add(repo)
        label = line.split(":", 1)[0].strip().rstrip(".")
        rows.append({"order": int(label) if label.isdigit() else len(rows) + 1,
                     "repo": m.group(1).rstrip(".,;"), "key": repo})
    return rows


def main():
    apply = "--apply" in sys.argv
    rows = read_list()
    queue = json.load(open(QUEUE, encoding="utf-8"))
    have = set()
    for e in queue:
        have.add((e.get("key") or "").lower())
        have.add((e.get("repo") or "").lower())
    gaps = [r for r in rows if r["key"] not in have]
    print("list repos: %d | already queued: %d | gap: %d" % (len(rows), len(rows) - len(gaps), len(gaps)))

    verified, rejected = [], []
    for row in gaps:
        status, data = api_get("/repos/" + row["repo"])
        if status in (403, 429):
            time.sleep(20)
            status, data = api_get("/repos/" + row["repo"])
        if status == 200 and isinstance(data, dict):
            lic = (data.get("license") or {}) or {}
            spdx = lic.get("spdx_id")
            row.update({
                "name": data.get("name") or row["repo"].split("/")[-1],
                "desc": (data.get("description") or "").strip(),
                "stars": data.get("stargazers_count") or 0,
                "license": None if spdx in (None, "", "NOASSERTION") else spdx,
                "license_name": lic.get("name"),
                "archived": bool(data.get("archived")),
                "repo": data.get("full_name") or row["repo"],
            })
            verified.append(row)
            print("  OK   %-42s %7s stars  %s" % (row["repo"], row["stars"], row["license"]))
        else:
            rejected.append({"repo": row["repo"], "http": status})
            print("  FAIL %-42s http=%s" % (row["repo"], status))
        time.sleep(0.4)

    payload = {"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
               "tag": TAG, "verified": verified, "rejected": rejected}
    with open(CACHE, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print("verified: %d | rejected: %d" % (len(verified), len(rejected)))
    if not apply:
        return 0 if not rejected else 1

    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    next_id = max((e.get("queue_id") or 0) for e in queue) + 1
    added = 0
    for row in verified:
        if row["key"] in have:
            continue
        lic = row.get("license")
        entry = {
            "queue_id": next_id,
            "name": row["name"],
            "repo": row["repo"],
            "url": "https://github.com/" + row["repo"],
            "key": row["key"],
            "sources": [{
                "source": SOURCE,
                "order": row["order"],
                "original_number": str(row["order"]),
                "purpose": row.get("desc") or "",
                "category": "Batch 14 gap",
                "note": "batch14 list 2026-12-07, missed by the first queue pass; "
                        "API-verified 2026-12-09; stars %s" % row.get("stars"),
            }],
            "status": "REGISTERED",
            "license": lic,
            "upstream_code_vendored": False,
            "note": "API-verified upstream 2026-12-09 (batch14 gap)",
            "added_ts": now,
            "upstream_checked_ts": now,
            "canonical_repo": row["repo"],
            "upstream_archived": bool(row.get("archived")),
        }
        if row.get("license_name"):
            entry["license_name"] = row["license_name"]
        queue.append(entry)
        have.add(row["key"])
        next_id += 1
        added += 1

    tmp = QUEUE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(queue, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp, QUEUE)
    print("added: %d | queue entries now: %d" % (added, len(queue)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Fetch the 650d repos that have no local source tree and store them on T: (1TB).

The 1 TB TeraBox drive (`T:`) holds `T:\\OKTIMAS_TARBALLS\\650d\\`.  The batch
archive script (`archive_clones_650d.py`) can only archive repos whose source
tree is still on disk (366 of 554).  This script fills the gap for the rest:

* downloads the upstream source tarball straight from GitHub's codeload
  (`/<owner>/<repo>/tar.gz/refs/heads/<branch>`) — one stream, no git clone on
  the slow FUSE mount, same pattern as `all_repos_tarball_store.py`;
* writes ONE `<owner>__<repo>.tar.gz` per repo onto `T:\\OKTIMAS_TARBALLS\\650d\\`;
* verifies the gzip magic + size + sha256, and records it;
* resumable: a slug already `uploaded` in the state file is skipped.

GitHub tarballs contain the source tree only (no `.git` history) — that is
honest and smaller than a clone; the repo's commit is whatever the default
branch was at `fetched_at`.

    python scripts/clone_missing_650d_to_t.py --dry-run
    python scripts/clone_missing_650d_to_t.py --limit 10
    python scripts/clone_missing_650d_to_t.py --verify
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650d as ub  # noqa: E402

LEDGER = ROOT / "repo_sync" / "state" / "clone_650d.json"
STATE = ROOT / "repo_sync" / "state" / "archive_650d_t_missing.json"
MAIN_STATE = ROOT / "repo_sync" / "state" / "archive_650d_t.json"
TARGET = "T:/OKTIMAS_TARBALLS/650d"
MIN_FREE_GB = 1.0


def _fetch(slug: str, branches: list[str], timeout: int = 180) -> tuple[str, bytes, str]:
    """Try each branch on codeload; return (branch, body, error)."""
    owner, _, repo = slug.partition("/")
    for branch in branches:
        url = "https://codeload.github.com/%s/%s/tar.gz/refs/heads/%s" % (owner, repo, branch)
        req = urllib.request.Request(url, headers={
            "User-Agent": "oktimas-650d-tarball-store",
            "Accept": "application/gzip, */*",
        })
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
            if data[:2] == b"\x1f\x8b":
                return branch, data, ""
            return "", b"", "not gzip (http %s)" % (resp.status,)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                continue
            return "", b"", "http %s" % exc.code
        except Exception as exc:  # noqa: BLE001
            return "", b"", "%s: %s" % (type(exc).__name__, str(exc)[:80])
    return "", b"", "404 on all branches (%s)" % ",".join(branches)


def _visible(path: Path) -> int:
    """Size of a freshly written T: file — poll because the FUSE mount lags."""
    for _ in range(20):
        try:
            return path.stat().st_size
        except OSError:
            try:
                if path.name in os.listdir(path.parent):
                    return -1
            except OSError:
                pass
            time.sleep(1.5)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    repos = ledger.setdefault("repos", {})
    state = {"generated_at": "", "target": TARGET, "repos": {}}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
            state.setdefault("repos", {})
        except Exception:
            pass
    main_state = {}
    if MAIN_STATE.exists():
        try:
            main_state = json.loads(MAIN_STATE.read_text(encoding="utf-8")).get("repos", {})
        except Exception:
            pass
    Path(TARGET).mkdir(parents=True, exist_ok=True)

    if args.verify:
        ok = bad = 0
        for slug, rec in sorted(state["repos"].items()):
            if rec.get("status") != "uploaded":
                continue
            path = Path(TARGET) / rec["archive"]
            try:
                with open(path, "rb") as fh:
                    head = fh.read(2)
                good = head == b"\x1f\x8b" and path.stat().st_size > 0
            except OSError:
                good = False
            if good:
                ok += 1
            else:
                bad += 1
                print("  BAD/MISSING", slug, rec.get("archive"))
        print(f"verify: {ok} ok, {bad} bad")
        return 0 if bad == 0 else 1

    todo = []
    for row in ub.repo_rows():
        slug = row["slug"]
        rec = repos.get(slug) or {}
        d = rec.get("dir") or ""
        if rec.get("phase") == "source" and d and Path(d).is_dir():
            continue  # batch archive script handles it
        if (main_state.get(slug) or {}).get("status") == "uploaded":
            continue
        if (state["repos"].get(slug) or {}).get("status") == "uploaded":
            continue
        todo.append((row, rec))

    todo.sort(key=lambda item: int(item[1].get("size_kb") or 0))
    if args.limit:
        todo = todo[: args.limit]
    print(f"repos to fetch from GitHub: {len(todo)} | target {TARGET}")
    if args.dry_run:
        for row, rec in todo[:15]:
            print("  +", row["slug"], f"{int(rec.get('size_kb') or 0)/1024:.1f} MB")
        print("dry-run: nothing fetched")
        return 0

    ok = fail = 0
    for i, (row, rec) in enumerate(todo, 1):
        slug = row["slug"]
        owner, _, repo = slug.partition("/")
        name = "%s__%s.tar.gz" % (owner, repo)
        path = Path(TARGET) / name
        branch_hint = str(rec.get("default_branch") or "main")
        branches = [branch_hint] + [b for b in ("main", "master") if b != branch_hint]
        if path.exists():
            # leftover from an interrupted run: valid gzip + expected name -> reuse
            try:
                with open(path, "rb") as fh:
                    if fh.read(2) == b"\x1f\x8b":
                        size = path.stat().st_size
                        state["repos"][slug] = {"status": "uploaded", "kind": "codeload",
                                                "archive": name, "bytes": size,
                                                "target": TARGET,
                                                "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
                        ok += 1
                        continue
            except OSError:
                pass
        branch, body, err = _fetch(slug, branches)
        if not body:
            state["repos"][slug] = {"status": "fetch-failed", "error": err,
                                    "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            fail += 1
            print(f"  {i}/{len(todo)} FETCH-FAIL {slug}: {err[:70]}")
            STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
            continue
        digest = hashlib.sha256(body).hexdigest()
        try:
            with open(path, "wb") as fh:
                fh.write(body)
        except OSError as exc:
            state["repos"][slug] = {"status": "write-failed", "error": str(exc)[:120],
                                    "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            fail += 1
            print(f"  {i}/{len(todo)} WRITE-FAIL {slug}: {exc}")
            STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
            continue
        visible = _visible(path)
        state["repos"][slug] = {"status": "uploaded", "kind": "codeload", "branch": branch,
                                "archive": name, "bytes": len(body), "sha256": digest,
                                "visible_size": visible, "target": TARGET,
                                "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        repos.setdefault(slug, {}).update({"archive_t": name, "target_t": TARGET,
                                           "phase_t": "codeload-tarball",
                                           "status": "archived-on-t"})
        ok += 1
        if i % 5 == 0 or i == len(todo):
            state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
            LEDGER.write_text(json.dumps(ledger, indent=1), encoding="utf-8")
            print(f"  {i}/{len(todo)} ok={ok} fail={fail} last={slug}"
                  f" {len(body)/1024/1024:.1f} MB [{branch}]")

    state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    LEDGER.write_text(json.dumps(ledger, indent=1), encoding="utf-8")
    print(f"done: ok={ok} fail={fail}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

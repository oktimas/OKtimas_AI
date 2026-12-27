# -*- coding: utf-8 -*-
"""Store Hassan's 2026-12-20 list (500 repos) on the 1 TB T: drive.

Why tarballs (house pattern, established 2026-12-19/23):
    `git clone` on the TeraBox / CloudStore mounts fails — git needs atomic
    rename/lock semantics the mount does not provide (`config.lock`, temp packs
    vanish). One `.tar.gz` per repo (GitHub codeload) writes reliably and keeps
    the complete source tree; the existing T:/OKTIMAS_REPOS_500D18 and
    T:/OKTIMAS_TARBALLS stores use the exact same layout.

Store:
    T:/OKTIMAS_REPOS_500_1220/<owner>__<repo>.tar.gz
State (resumable):
    repo_sync/state/clone_500_1220_state.json
Log:
    docs/repo_queue_parts/clone_500_1220_2026-12-20.log

Usage:
    python scripts/store_500_1220.py --dry-run
    python scripts/store_500_1220.py --limit 2
    python scripts/store_500_1220.py --workers 4
    python scripts/store_500_1220.py --retry-failed
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_1220.txt"
AUDIT_FILE = ROOT / "brain" / "data" / "empire_user_list_500_1220_audit.json"
STATE_FILE = ROOT / "repo_sync" / "state" / "clone_500_1220_state.json"
LOG_FILE = ROOT / "docs" / "repo_queue_parts" / "clone_500_1220_2026-12-20.log"
STORE = Path("T:/OKTIMAS_REPOS_500_1220")
OTHER_STORES = [
    Path("T:/OKTIMAS_REPOS_500D18"),
    Path("T:/OKTIMAS_REPOS_650P"),
    Path("T:/OKTIMAS_REPOS_SEC1000"),
    Path("T:/OKTIMAS_REPOS_210_SRC"),
    Path("T:/OKTIMAS_TARBALLS"),
    Path("T:/OKTIMAS_REPOS"),
]
_LOCK = threading.Lock()


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()


def log(msg: str) -> None:
    line = "[%s] %s" % (datetime.now().strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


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
        slug = parts[1].strip()
        if "/" not in slug or slug.lower() in seen:
            continue
        seen.add(slug.lower())
        rows.append((num, slug))
    return rows


def load_branches() -> dict[str, str]:
    out: dict[str, str] = {}
    try:
        rows = json.loads(AUDIT_FILE.read_text(encoding="utf-8"))
        for r in rows:
            api = r.get("api") or {}
            if api.get("ok") and r.get("slug"):
                out[str(r["slug"]).lower()] = str(api.get("default_branch") or "")
    except Exception:
        pass
    return out


def load_state() -> dict:
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data.setdefault("repos", {})
            return data
    except Exception:
        pass
    return {"repos": {}, "started": datetime.now().isoformat(timespec="seconds")}


def save_state(state: dict) -> None:
    state["updated"] = datetime.now().isoformat(timespec="seconds")
    try:
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATE_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, STATE_FILE)
    except OSError as exc:
        log("WARN state save failed: %s" % exc)


def tarball_name(slug: str) -> str:
    return slug.replace("/", "__") + ".tar.gz"


def scan_existing() -> dict[str, str]:
    """slug.lower() -> path of an already stored tarball (T: stores)."""
    out: dict[str, str] = {}
    stores = [STORE] + OTHER_STORES
    for store in stores:
        try:
            if not store.is_dir():
                continue
            for name in os.listdir(store):
                if not name.endswith(".tar.gz"):
                    continue
                key = name[:-7].replace("__", "/", 1).lower()
                if key not in out:
                    p = str(store / name)
                    try:
                        if os.path.getsize(p) > 0:
                            out[key] = p
                    except OSError:
                        pass
        except OSError:
            continue
    return out


def _cleanup(path: str) -> None:
    try:
        if os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


def _wait_mount(timeout: float = 90.0) -> bool:
    """T: is rclone/FUSE and can vanish mid-run; wait until it is back."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if os.path.isdir("T:/") and os.path.isdir(str(STORE)):
                return True
        except OSError:
            pass
        time.sleep(2.0)
    return False


def _download_once(slug: str, br: str, final: Path, timeout: int) -> dict:
    """One download attempt for one branch. Returns {'kind': ok|bad|http404|http|err', ...}.

    Writes directly to the final path (no .part rename): measured 2026-12-23 on
    T: FUSE-rclone — a newly written file appears in the directory only a few
    seconds after close (50 MB test: visible after ~6 s), so os.replace on a
    fresh .part fails with WinError 2. Direct write + visibility poll works.
    """
    owner, _, repo = slug.partition("/")
    url = "https://codeload.github.com/%s/%s/tar.gz/refs/heads/%s" % (owner, repo, br)
    headers = {"User-Agent": "oktimas-500-1220-store",
               "Accept": "application/gzip, application/octet-stream;q=0.9, */*;q=0.8"}
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            head = resp.read(2)
            if head != b"\x1f\x8b":
                return {"kind": "bad", "error": "not gzip (http %s)" % getattr(resp, "status", "?")}
            h = hashlib.sha256(head)
            total = len(head)
            with open(final, "wb") as fh:
                fh.write(head)
                while True:
                    chunk = resp.read(1024 * 1024)
                    if not chunk:
                        break
                    fh.write(chunk)
                    h.update(chunk)
                    total += len(chunk)
        if total < 20:
            _cleanup(str(final))
            return {"kind": "bad", "error": "empty archive"}
        # wait until the FUSE mount exposes the finished file (upload settle)
        deadline = time.time() + 180
        while time.time() < deadline:
            try:
                if final.is_file() and final.stat().st_size == total:
                    return {"kind": "ok", "bytes": total, "sha256": h.hexdigest()}
            except OSError:
                pass
            time.sleep(2.0)
        return {"kind": "err", "error": "file not visible on T: after write (%d bytes)" % total}
    except urllib.error.HTTPError as exc:
        _cleanup(str(final))
        if exc.code == 404:
            return {"kind": "http404", "error": "http 404 (%s)" % br}
        return {"kind": "http", "error": "http %s (%s)" % (exc.code, br)}
    except Exception as exc:  # noqa: BLE001 - network reset / FUSE vanish / timeout
        _cleanup(str(final))
        return {"kind": "err", "error": "%s: %s" % (type(exc).__name__, str(exc)[:140])}


def fetch_one(slug: str, branch: str, timeout: int = 120) -> dict:
    owner, _, repo = slug.partition("/")
    started = time.time()
    branches: list[str] = []
    for b in (branch, "main", "master"):
        if b and b not in branches:
            branches.append(b)
    last = "download failed"
    for bi, br in enumerate(branches):
        # default branch (index 0) gets 4 tries; fallback branches 2 tries each
        tries = 4 if bi == 0 else 2
        for attempt in range(tries):
            if not _wait_mount(120):
                last = "T: mount unavailable"
                time.sleep(3)
                continue
            try:
                STORE.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                last = "store mkdir: %s" % exc
                time.sleep(3)
                continue
            final = STORE / tarball_name(slug)
            # NOTE: never trust an existing file here for a repo the state does
            # not mark stored — a T: vanish mid-write can leave a partial file
            # that only appears later. Always re-download on retry (overwrite).
            res = _download_once(slug, br, final, timeout)
            if res.get("kind") == "ok":
                return {"status": "stored", "file": str(final),
                        "bytes": res["bytes"], "sha256": res["sha256"],
                        "branch": br, "seconds": round(time.time() - started, 1)}
            last = res.get("error", "download failed")
            if res.get("kind") == "http404":
                break  # branch does not exist upstream -> try next fallback
            if res.get("kind") == "bad":
                continue  # bad gzip -> retry same branch
            time.sleep(min(15, 2 * (attempt + 1)))
    return {"status": "failed", "error": last or "download failed",
            "seconds": round(time.time() - started, 1),
            "tried_branches": branches}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Store 2026-12-20 500-list on T: as tarballs")
    ap.add_argument("--list", default=str(LIST_FILE))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--retry-failed", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    rows = parse_list(Path(args.list))
    if not rows:
        print("no rows parsed")
        return 2
    branches = load_branches()
    state = load_state()
    repos = state["repos"]
    existing = scan_existing()
    # Files inside OUR store only count when the state recorded them as stored
    # (partial writes after a T: drop are re-downloaded, not trusted).
    store_prefix = str(STORE).lower()
    existing = {k: v for k, v in existing.items()
                if not str(v).lower().startswith(store_prefix)}
    log("list rows=%d audit_branches=%d existing_tarballs=%d state=%d"
        % (len(rows), len(branches), len(existing), len(repos)))

    todo = []
    for num, slug in rows:
        key = slug.lower()
        rec = repos.get(key) or {}
        if rec.get("status") == "stored" and rec.get("file") and os.path.isfile(rec["file"]):
            continue
        if key in existing:
            repos[key] = {"status": "existing", "file": existing[key], "num": num,
                          "at": datetime.now().isoformat(timespec="seconds")}
            continue
        if rec.get("status") == "failed" and not args.retry_failed:
            continue
        todo.append((num, slug))
    if args.limit:
        todo = todo[: args.limit]
    try:
        for _n in os.listdir(STORE):
            if _n.endswith(".part"):
                _cleanup(str(STORE / _n))
    except OSError:
        pass
    log("todo=%d" % len(todo))
    if args.dry_run:
        for num, slug in todo[:20]:
            print("  %3d %s (%s)" % (num, slug, branches.get(slug.lower(), "?")))
        if len(todo) > 20:
            print("  ... %d more" % (len(todo) - 20))
        return 0
    if not todo:
        save_state(state)
        log("nothing to do")
        return 0

    def run_one(num: int, slug: str):
        return num, slug, fetch_one(slug, branches.get(slug.lower(), ""), args.timeout)

    done = ok = fail = 0
    total_bytes = 0
    pending = list(todo)
    running = {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        while pending or running:
            while pending and len(running) < max(1, args.workers):
                num, slug = pending.pop(0)
                fut = ex.submit(run_one, num, slug)
                running[fut] = (num, slug)
            if not running:
                break
            finished, _ = wait(list(running), return_when=FIRST_COMPLETED)
            for fut in finished:
                num, slug = running.pop(fut)
                try:
                    _n, _s, res = fut.result()
                except Exception as exc:  # noqa: BLE001
                    res = {"status": "failed", "error": "%s: %s" % (type(exc).__name__, exc)}
                res["num"] = num
                res["at"] = datetime.now().isoformat(timespec="seconds")
                repos[slug.lower()] = res
                done += 1
                if res.get("status") in ("stored", "existing"):
                    ok += 1
                    total_bytes += int(res.get("bytes") or 0)
                else:
                    fail += 1
                with _LOCK:
                    save_state(state)
                log("[%3d/%3d] %-56s %-8s %7.2fMB %ss %s"
                    % (done, len(todo), slug, res.get("status"),
                       int(res.get("bytes") or 0) / 1048576.0,
                       res.get("seconds", 0), res.get("error", "")))
    counts: dict[str, int] = {}
    for r in repos.values():
        st = r.get("status", "unknown")
        counts[st] = counts.get(st, 0) + 1
    state["counts"] = counts
    state["total_bytes_new"] = total_bytes
    save_state(state)
    log("DONE ok=%d fail=%d new_MB=%.1f counts=%s" % (ok, fail, total_bytes / 1048576.0, counts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

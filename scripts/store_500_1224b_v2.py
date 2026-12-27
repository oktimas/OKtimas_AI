# -*- coding: utf-8 -*-
"""Store Hassan's 2026-12-24 500-list on the 1 TB T: drive — v2 (robust).

Why v2 (measured 2026-12-23/24):
  * T: is a TeraBox FUSE-rclone mount that vanishes when hammered and cannot
    host git metadata; one `.tar.gz` per repo is the house pattern.
  * Writing directly to T: works, but a fresh file becomes visible only a few
    seconds after close and the mount can drop mid-write.
  * So: download the exact upstream snapshot to a LOCAL temp file first
    (fast, reliable), then copy it to T: and verify its exact size. If T: is
    unavailable > 60s the run stops cleanly and the next run resumes.

Store:
    T:/OKTIMAS_REPOS_500_1224b/<owner>__<repo>.tar.gz
State (resumable, shared with earlier runs):
    repo_sync/state/clone_500_1224b_state.json
Log:
    docs/repo_queue_parts/clone_500_1224b_2026-12-24.log

Usage:
    python -X utf8 -u scripts/store_500_1224b_v2.py --limit 2
    python -X utf8 -u scripts/store_500_1224b_v2.py --max-seconds 540
    python -X utf8 -u scripts/store_500_1224b_v2.py
    python -X utf8 -u scripts/store_500_1224b_v2.py --verify
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import queue
import shutil
import tempfile
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_1224b.txt"
AUDIT_FILE = ROOT / "brain" / "data" / "empire_user_list_500_1224b_audit.json"
STATE_FILE = ROOT / "repo_sync" / "state" / "clone_500_1224b_state.json"
LOG_FILE = ROOT / "docs" / "repo_queue_parts" / "clone_500_1224b_2026-12-24.log"
STORE = Path("T:/OKTIMAS_REPOS_500_1224b")
TMP_DIR = Path(tempfile.gettempdir()) / "oktimas_500_1224b_tmp"
TOTAL_ROWS = 500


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


def load_meta() -> dict[str, dict]:
    out: dict[str, dict] = {}
    try:
        rows = json.loads(AUDIT_FILE.read_text(encoding="utf-8"))
        for r in rows:
            api = r.get("api") or {}
            if r.get("slug") and api.get("ok"):
                out[str(r["slug"]).lower()] = {
                    "branch": str(api.get("default_branch") or ""),
                    "size_kb": int(api.get("size_kb") or 0),
                }
    except Exception:
        pass
    return out


def load_excluded() -> dict[str, str]:
    """Rows deliberately not stored (recorded in the batch stats ledger)."""
    try:
        stats = json.loads((ROOT / "brain" / "data" / "empire_batch_500_1224b_stats.json")
                           .read_text(encoding="utf-8"))
        return {str(e.get("slug", "")).lower(): str(e.get("reason", "excluded"))
                for e in (stats.get("excluded") or []) if e.get("slug")}
    except Exception:
        return {}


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


def t_ready() -> bool:
    try:
        return os.path.isdir("T:/") and os.path.isdir(str(STORE))
    except OSError:
        return False


def wait_for_t(max_wait: int = 90) -> bool:
    deadline = time.time() + max_wait
    while time.time() < deadline:
        try:
            if os.path.isdir("T:/"):
                if os.path.isdir(str(STORE)):
                    return True
                try:
                    os.makedirs(str(STORE), exist_ok=True)
                    return True
                except OSError:
                    pass
        except OSError:
            pass
        time.sleep(3)
    return False


def _cleanup(path) -> None:
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


class TooLarge(Exception):
    pass


def download_tarball(slug: str, branch: str, deadline: float,
                     max_bytes: int) -> tuple[Path | None, int, str, str]:
    """Download to local temp. Returns (path, bytes, sha256, source_url|error)."""
    urls = ["https://codeload.github.com/%s/tar.gz/HEAD" % slug]
    for b in (branch, "main", "master"):
        if b:
            u = "https://codeload.github.com/%s/tar.gz/refs/heads/%s" % (slug, b)
            if u not in urls:
                urls.append(u)
    last = "download failed"
    for url in urls:
        for attempt in range(2):
            if time.time() > deadline:
                return None, 0, "", "download timeout"
            TMP_DIR.mkdir(parents=True, exist_ok=True)
            fd, tmp_name = tempfile.mkstemp(prefix="okt500_", suffix=".tgz", dir=str(TMP_DIR))
            os.close(fd)
            tmp = Path(tmp_name)
            try:
                req = urllib.request.Request(
                    url, headers={"User-Agent": "oktimas-500-1224-store",
                                  "Accept": "application/gzip, application/octet-stream;q=0.9, */*;q=0.8"})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    head = resp.read(2)
                    if head != b"\x1f\x8b":
                        _cleanup(tmp)
                        last = "not gzip (http %s)" % getattr(resp, "status", "?")
                        break
                    h = hashlib.sha256(head)
                    total = len(head)
                    with open(tmp, "wb") as fh:
                        fh.write(head)
                        while True:
                            if time.time() > deadline:
                                raise TimeoutError("download timeout")
                            chunk = resp.read(1024 * 1024)
                            if not chunk:
                                break
                            total += len(chunk)
                            if total > max_bytes:
                                raise TooLarge("archive > %dMB" % (max_bytes // 1048576))
                            fh.write(chunk)
                            h.update(chunk)
                if total < 20:
                    _cleanup(tmp)
                    last = "empty archive"
                    break
                # cheap local structural check: gzip header + first tar block
                with gzip.open(tmp, "rb") as gz:
                    if len(gz.read(1024)) < 512:
                        _cleanup(tmp)
                        last = "tar block unreadable"
                        break
                return tmp, total, h.hexdigest(), url
            except urllib.error.HTTPError as exc:
                _cleanup(tmp)
                last = "http %s" % exc.code
                if exc.code == 404:
                    break  # try next URL
                time.sleep(2)
            except TooLarge as exc:
                _cleanup(tmp)
                return None, 0, "", str(exc)
            except Exception as exc:  # noqa: BLE001
                _cleanup(tmp)
                last = "%s: %s" % (type(exc).__name__, str(exc)[:120])
                time.sleep(2)
    return None, 0, "", last


def copy_to_t_verified(local: Path, remote: Path, deadline: float,
                       attempts: int = 4) -> tuple[bool, str]:
    """Copy local file to T: and verify exact size (mount-flap aware)."""
    size = local.stat().st_size
    last = "copy failed"
    for attempt in range(attempts):
        if time.time() > deadline:
            return False, "write timeout"
        if not wait_for_t(60):
            return False, "T: mount unavailable"
        try:
            os.makedirs(str(STORE), exist_ok=True)
            with open(local, "rb") as src, open(remote, "wb") as dst:
                while True:
                    if time.time() > deadline:
                        raise TimeoutError("write timeout")
                    chunk = src.read(1024 * 1024)
                    if not chunk:
                        break
                    dst.write(chunk)
            # FUSE exposes the finished file a few seconds after close
            vis_deadline = time.time() + 120
            while time.time() < vis_deadline:
                if time.time() > deadline:
                    return False, "write timeout"
                try:
                    if os.path.isfile(remote) and os.path.getsize(remote) == size:
                        return True, ""
                except OSError:
                    pass
                time.sleep(2)
            last = "file not visible/size mismatch after write"
        except Exception as exc:  # noqa: BLE001
            last = "%s: %s" % (type(exc).__name__, str(exc)[:120])
        time.sleep(2 + attempt * 2)
    return False, last


def reconcile_stored(repos: dict, allowed: set) -> int:
    """Reset stored entries whose T: file vanished after a mount flap.

    Only called when the T: mount is readable right now (t_ready()); otherwise
    we would misjudge every stored file as missing.  A freshly re-mounted T:
    can still expose an empty directory for a moment, so a large missing ratio
    is treated as a mount anomaly and nothing is reset (2026-12-25: one such
    false reconcile reset 252 stored rows).
    """
    if not t_ready():
        return 0
    missing = []
    total = 0
    for key, rec in list(repos.items()):
        if key not in allowed or rec.get("status") not in ("stored", "existing"):
            continue
        total += 1
        p = rec.get("file") or ""
        try:
            good = bool(p) and os.path.isfile(p)
            if good and rec.get("bytes"):
                good = os.path.getsize(p) == int(rec["bytes"])
        except OSError:
            good = False
        if not good:
            missing.append(key)
    if total and len(missing) > max(10, total // 4):
        return 0  # mount anomaly — do not reset a large share at once
    for key in missing:
        rec = dict(repos[key])
        rec["prev_status"] = rec.get("status")
        rec["status"] = "failed"
        rec["error"] = "file missing on T after re-sync"
        rec["at"] = datetime.now().isoformat(timespec="seconds")
        repos[key] = rec
    return len(missing)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Store 2026-12-24 500-list on T (v2)")
    ap.add_argument("--workers", type=int, default=3,
                    help="parallel local downloads; T: copies are serialized")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-seconds", type=int, default=0)
    ap.add_argument("--per-repo-timeout", type=int, default=900)
    ap.add_argument("--max-bytes", type=int, default=2_500_000_000)
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args(argv)

    rows = parse_list(LIST_FILE)
    meta = load_meta()
    state = load_state()
    repos = state["repos"]

    if args.verify:
        ok = bad = missing = 0
        for num, slug in rows:
            rec = repos.get(slug.lower()) or {}
            if rec.get("status") in ("excluded", "missing_upstream"):
                continue
            if rec.get("status") not in ("stored", "existing"):
                missing += 1
                continue
            p = rec.get("file", "")
            good = False
            try:
                if p and os.path.isfile(p):
                    if rec.get("bytes"):
                        good = os.path.getsize(p) == int(rec["bytes"])
                    else:
                        good = os.path.getsize(p) > 0
                    if good:
                        with gzip.open(p, "rb") as gz:
                            good = len(gz.read(512)) >= 512
            except Exception:
                good = False
            if good:
                ok += 1
            else:
                bad += 1
                print("  bad:", slug, p)
        print("verify: ok=%d bad=%d missing=%d / %d" % (ok, bad, missing, TOTAL_ROWS))
        return 0 if not bad and not missing else 1

    SKIP_UPSTREAM = {}  # 500/500 live on GitHub (audit 2026-12-24)
    EXCLUDED = load_excluded()
    allowed = {slug.lower() for _, slug in rows}
    reset = reconcile_stored(repos, allowed)
    if reset:
        log("reconcile: %d stored files missing on T - queued for retry" % reset)
        save_state(state)
    todo = []
    for num, slug in rows:
        key = slug.lower()
        rec = repos.get(key) or {}
        if rec.get("status") in ("stored", "existing") and rec.get("file"):
            continue
        if key in EXCLUDED:
            repos[key] = {"num": num, "status": "excluded", "error": EXCLUDED[key],
                          "at": datetime.now().isoformat(timespec="seconds")}
            continue
        if key not in meta:
            # not verified live on GitHub in the audit (dead / removed upstream)
            repos[key] = {"num": num, "status": "missing_upstream",
                          "error": "not verified on GitHub audit (dead/removed)",
                          "at": datetime.now().isoformat(timespec="seconds")}
            continue
        if key in SKIP_UPSTREAM:
            repos[key] = {"num": num, "status": "missing_upstream",
                          "error": SKIP_UPSTREAM[key],
                          "at": datetime.now().isoformat(timespec="seconds")}
            continue
        todo.append((num, slug))
    # smallest first: quick wins, giants late
    todo.sort(key=lambda t: (meta.get(t[1].lower(), {}).get("size_kb") or 10 ** 9, t[0]))
    todo_all = len(todo)
    if args.limit:
        todo = todo[: args.limit]
    log("v2 list rows=%d done_in_state=%d todo=%d (run_limit=%d)"
        % (len(rows), len(rows) - todo_all, todo_all, len(todo)))
    if not todo:
        log("nothing to do — all stored")
        return 0

    if not wait_for_t(90):
        log("T: mount unavailable at start — stopping cleanly; re-run to resume")
        return 0

    # remove stale local temp files from earlier interrupted runs (our prefix only)
    try:
        if TMP_DIR.is_dir():
            for _f in TMP_DIR.iterdir():
                if _f.is_file() and _f.name.startswith("okt500_"):
                    _f.unlink(missing_ok=True)
    except OSError:
        pass

    started = time.time()
    q: "queue.Queue[tuple[int, int, str]]" = queue.Queue()
    for idx, (num, slug) in enumerate(todo, 1):
        q.put((idx, num, slug))
    state_lock = threading.Lock()
    write_lock = threading.Lock()
    stop = threading.Event()
    counters = {"ok": 0, "fail": 0}

    def process(idx: int, num: int, slug: str) -> None:
        if stop.is_set():
            return
        if not wait_for_t(60):
            log("T: mount unavailable — stopping cleanly; re-run to resume")
            stop.set()
            return
        t0 = time.time()
        deadline = t0 + args.per_repo_timeout
        branch = meta.get(slug.lower(), {}).get("branch", "")
        local = None
        try:
            local, nbytes, sha, src = download_tarball(slug, branch, deadline, args.max_bytes)
            if local is None:
                with state_lock:
                    repos[slug.lower()] = {"num": num, "status": "failed",
                                           "error": str(src)[:160],
                                           "at": datetime.now().isoformat(timespec="seconds")}
                    save_state(state)
                    counters["fail"] += 1
                    log("[%3d/%3d] %-56s failed(dl) %s" % (idx, len(todo), slug, str(src)[:90]))
                return
            remote = STORE / tarball_name(slug)
            with write_lock:
                if stop.is_set():
                    return
                wrote, err = copy_to_t_verified(local, remote, deadline)
            if not wrote:
                with state_lock:
                    repos[slug.lower()] = {"num": num, "status": "failed",
                                           "error": "write: " + err,
                                           "at": datetime.now().isoformat(timespec="seconds")}
                    save_state(state)
                    counters["fail"] += 1
                    log("[%3d/%3d] %-56s failed(wr) %s" % (idx, len(todo), slug, err[:90]))
                    if "mount unavailable" in err:
                        log("T: mount gone — stopping cleanly")
                        stop.set()
                return
            with state_lock:
                repos[slug.lower()] = {
                    "num": num, "status": "stored", "file": str(remote),
                    "bytes": nbytes, "sha256": sha, "source": src,
                    "seconds": round(time.time() - t0, 1),
                    "at": datetime.now().isoformat(timespec="seconds"),
                }
                save_state(state)
                counters["ok"] += 1
                log("[%3d/%3d] %-56s stored %7.2fMB %ss"
                    % (idx, len(todo), slug, nbytes / 1048576.0, round(time.time() - t0, 1)))
        finally:
            _cleanup(local)

    def worker() -> None:
        while not stop.is_set():
            if args.max_seconds and (time.time() - started) > args.max_seconds:
                stop.set()
                break
            try:
                idx, num, slug = q.get_nowait()
            except queue.Empty:
                break
            process(idx, num, slug)

    n_workers = max(1, min(args.workers, 4, len(todo)))
    threads = [threading.Thread(target=worker, name="store-%d" % i, daemon=False)
               for i in range(n_workers)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()

    counts: dict[str, int] = {}
    for r in repos.values():
        st = r.get("status", "unknown")
        counts[st] = counts.get(st, 0) + 1
    state["counts"] = counts
    save_state(state)
    log("v2 run DONE ok=%d fail=%d counts=%s" % (counters["ok"], counters["fail"], counts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

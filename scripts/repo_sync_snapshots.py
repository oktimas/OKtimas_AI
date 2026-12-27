#!/usr/bin/env python3
"""Source snapshots for Hassan's 948 list — one tar.gz per repo, spread over the
CloudStore X drives (G:, T:, U:, V:, W:, X:, Y:, Z:) so C: and D: stay untouched.

Why snapshots: on these cloud mounts `git checkout` writes thousands of tiny
files and crawls, but a single-file download runs at tens of MB/s.  A tarball is
the complete upstream source of the default branch, hash-verified, and can be
extracted on demand:

    tar -xzf U:\\OKTIMAS_SNAPSHOTS\\owner__repo.tar.gz -C <dest>

Every row keeps: native brain module (580/580), git identity (treeless/real
clone in repo_sync/state/disk_inventory.json), and this source snapshot.

Reads : brain.user_batch_948, repo_sync/state/upstream_ledger.json
Writes: <drive>:\\OKTIMAS_SNAPSHOTS\\*.tar.gz
        repo_sync/state/snapshots.json  (resumable)
        repo_sync/SNAPSHOTS.md

    python scripts/repo_sync_snapshots.py --limit 20
    python scripts/repo_sync_snapshots.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tarfile
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from brain import user_batch_948 as ub  # noqa: E402

STATE = ROOT / "repo_sync" / "state" / "snapshots.json"
REPORT = ROOT / "repo_sync" / "SNAPSHOTS.md"
LEDGER = ROOT / "repo_sync" / "state" / "upstream_ledger.json"
ALIASES = ROOT / "repo_sync" / "targets" / "slug_aliases.json"

DRIVES = [f"{d}:\\" for d in ("T", "E", "G", "U", "V", "W", "X", "Y", "Z")]
SUBDIR = "OKTIMAS_SNAPSHOTS"
# Hassan's 1TB drive T: is the primary target (2026-12-23); E: is the USB
# fallback.  Old CloudStore snapshots were also dropped into OKTIMAS_TARBALLS.
SUBDIRS_SEARCH = ("OKTIMAS_SNAPSHOTS", "OKTIMAS_TARBALLS")
PRIORITY_DRIVES = ("T", "E")
MIN_FREE = 300_000_000          # keep 0.3 GB head-room per drive
MAX_BYTES = 400_000_000         # skip absurdly huge snapshot (>400 MB)


def _call_with_timeout(fn, timeout: float, default):
    """Run a filesystem probe in a daemon thread; unresponsive CloudStore mounts
    can block Windows API calls forever (observed 2026-12-19: P:, Q:, W:, V:).
    A hung probe is abandoned and remembered as dead for this run."""
    box: dict[str, object] = {}

    def runner():
        try:
            box["value"] = fn()
        except Exception as exc:  # noqa: BLE001
            box["error"] = exc

    th = threading.Thread(target=runner, daemon=True)
    th.start()
    th.join(timeout)
    if th.is_alive():
        return False, default
    if "error" in box:
        return False, default
    return True, box.get("value", default)


_DEAD_LETTERS: set[str] = set()
_DRIVE_CACHE: tuple[float, list[str]] = (0.0, [])


def discover_drives() -> list[str]:
    """T: (1TB TeraBox) and E: (USB) first, then any other fixed/remote letter.
    Hanging mounts are timed out after 10s and skipped; cached for 60s."""
    global _DRIVE_CACHE
    now = time.time()
    if _DRIVE_CACHE[1] and now - _DRIVE_CACHE[0] < 60:
        return [d for d in _DRIVE_CACHE[1] if d[0] not in _DEAD_LETTERS]
    found = []
    for letter in "TEGHIJKLMNOPQRSUVWXYZ":
        if letter in _DEAD_LETTERS or letter in "ABCDF":
            continue
        root = f"{letter}:\\"
        ok, exists = _call_with_timeout(lambda root=root: Path(root).exists(), 10.0, False)
        if not ok:
            _DEAD_LETTERS.add(letter)
            continue
        if exists:
            found.append(root)
    _DRIVE_CACHE = (now, found)
    return found or [d for d in DRIVES if d[0] not in _DEAD_LETTERS]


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


def load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _save_state(path: Path, state: dict) -> None:
    """Atomic-ish save that never crashes the worker (OneDrive ocasionally
    refuses a replace; retry a few times)."""
    for _ in range(4):
        try:
            tmp = path.with_suffix(path.suffix + ".tmp")
            tmp.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
            tmp.replace(path)
            return
        except OSError:
            time.sleep(1.0)
    try:
        path.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


_FREE_CACHE: dict[str, tuple[float, float]] = {}
FREE_CACHE_SECONDS = 120
# Drives reporting absurdly huge "free" space are stale/placeholder mounts,
# never write snapshots there.  T: (1TB TeraBox) reports ~1100 GB — legitimate,
# so the sanity cap is 8 TB.
MAX_SANE_FREE_GB = 8000.0


def _win_free_bytes(root: str) -> float:
    if sys.platform != "win32":
        return shutil.disk_usage(root).free / 1e9
    import ctypes
    avail = ctypes.c_ulonglong(0)
    total = ctypes.c_ulonglong(0)
    free = ctypes.c_ulonglong(0)
    ok = ctypes.windll.kernel32.GetDiskFreeSpaceExW(
        ctypes.c_wchar_p(root), ctypes.byref(avail),
        ctypes.byref(total), ctypes.byref(free))
    return avail.value / 1e9 if ok else 0.0


def free_gb(p: Path) -> float:
    """Fast, timeout-safe free-space probe — cloud mounts hang on shutil.disk_usage."""
    root = str(p.anchor) + "\\"
    now = time.time()
    hit = _FREE_CACHE.get(root)
    if hit and now - hit[0] < FREE_CACHE_SECONDS:
        return hit[1]
    ok, gb = _call_with_timeout(lambda: _win_free_bytes(root), 20.0, 0.0)
    if not ok:
        _DEAD_LETTERS.add(root[0])
        gb = 0.0
    _FREE_CACHE[root] = (now, gb)
    return gb


def pick_drive() -> Path | None:
    """Pick a usable drive: 1TB T: is the primary (2026-12-23), E: the USB
    fallback. T: is retried a few times before falling back, because a slow
    TeraBox write can make one probe time out."""
    # --- primary: T: (1TB) ---
    for attempt in range(10):
        if "T" not in _DEAD_LETTERS:
            p = Path("T:\\")
            okd, exists = _call_with_timeout(lambda: p.exists(), 15.0, False)
            if okd and exists:
                f = free_gb(p)
                if f >= MIN_FREE / 1e9 and f <= MAX_SANE_FREE_GB:
                    out = p / SUBDIR
                    ok, _ = _call_with_timeout(
                        lambda: out.mkdir(parents=True, exist_ok=True), 30.0, None)
                    if ok:
                        return out
        _DEAD_LETTERS.discard("T")
        _FREE_CACHE.pop("T:\\", None)
        time.sleep(3 + attempt * 2)
    # --- fallback: other connected drives (E: USB, cloud letters) ---
    best = None
    for d in discover_drives():
        letter = d[0]
        if letter in ("C", "D", "A", "B", "T"):
            continue
        p = Path(d)
        f = free_gb(p)
        if f <= 0 or f < MIN_FREE / 1e9 or f > MAX_SANE_FREE_GB:
            continue
        prio = 2 if letter in PRIORITY_DRIVES else 1
        score = (prio, f)
        if best is None or score > best[1]:
            best = (p, score)
    if best is None:
        return None
    out = best[0] / SUBDIR
    ok, _ = _call_with_timeout(lambda: out.mkdir(parents=True, exist_ok=True), 20.0, None)
    if not ok:
        _DEAD_LETTERS.add(best[0].drive[0])
        return None
    return out


def download(url: str, dest: Path, timeout: int = 300) -> tuple[bool, str, int]:
    req = urllib.request.Request(url, headers={"User-Agent": "oktimas-snapshot"})
    if TOKEN and "github.com" in url:
        req.add_header("Authorization", "Bearer " + TOKEN)
    tmp = dest.with_suffix(dest.suffix + ".part")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            total = 0
            with open(tmp, "wb") as fh:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > MAX_BYTES:
                        fh.close()
                        tmp.unlink(missing_ok=True)
                        return False, "too_large", total
                    fh.write(chunk)
        tmp.replace(dest)
        return True, "ok", total
    except urllib.error.HTTPError as exc:
        tmp.unlink(missing_ok=True)
        return False, f"http_{exc.code}", 0
    except Exception as exc:
        tmp.unlink(missing_ok=True)
        return False, f"err_{type(exc).__name__}", 0


def sha256(path: Path, attempts: int = 5) -> str:
    """Cloud mounts can briefly refuse reads right after a rename — retry."""
    last = None
    for i in range(attempts):
        try:
            h = hashlib.sha256()
            with open(path, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            return h.hexdigest()
        except OSError as exc:
            last = exc
            time.sleep(1.5 * (i + 1))
    return ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only-missing", action="store_true", default=True)
    ap.add_argument("--shard", default="0/1",
                    help="i/n — only repo indices where index %% n == i (parallel workers)")
    ap.add_argument("--state", default=str(STATE), help="state file (per shard)")
    ap.add_argument("--merge", action="store_true",
                    help="merge every snapshots*.json shard into one report and exit")
    ap.add_argument("--verify", action="store_true",
                    help="open every recorded snapshot and validate the gzip/tar stream")
    args = ap.parse_args(argv)

    if args.verify or args.merge:
        merged = {"updated": None, "repos": {}}
        # shard state files are the source of truth; the old merged file is
        # only a fallback when no shards exist
        _shards = sorted((ROOT / "repo_sync" / "state").glob("snapshots_shard*.json"))
        for path in (_shards or [STATE]):
            data = load(path, {})
            for k, v in (data.get("repos") or {}).items():
                if v.get("status") == "ok" or k not in merged["repos"]:
                    merged["repos"][k] = v
        merged["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        _save_state(STATE, merged)
        _write_report(merged)
        ok = sum(1 for v in merged["repos"].values() if v.get("status") == "ok")
        print(f"[snap] merged shards -> ok={ok} total={len(merged['repos'])}")
        if not args.verify:
            return 0
        good, bad, members = 0, [], 0
        for k, v in merged["repos"].items():
            if v.get("status") != "ok":
                continue
            try:
                with tarfile.open(v["path"], "r:gz") as tf:
                    members += sum(1 for _ in tf)
                good += 1
            except Exception as exc:
                bad.append((k, v.get("path"), str(exc)[:70]))
        print(f"[snap] VERIFIED ok={good} corrupt={len(bad)} members={members}")
        for item in bad[:20]:
            print("   corrupt:", item)
        return 1 if bad else 0

    state_path = Path(args.state)
    state = load(state_path, {"updated": None, "repos": {}})
    repos = state.setdefault("repos", {})
    ledger = load(LEDGER, {}).get("repos", {})
    aliases = load(ALIASES, {})
    mirror_urls = aliases.get("mirror_urls", {})
    alias_map = aliases.get("aliases", {})

    rows = ub.repo_rows()
    # Rows with no public git repository (verified 404, no mirror) are recorded
    # as `mirrorless` and never downloaded — see repo_sync/MIRRORLESS_24.md.
    inv = load(ROOT / "repo_sync" / "state" / "disk_inventory.json", {})
    have_slugs = {k.lower() for k in (inv.get("by_slug") or {})}
    mirrorless_rows = set()
    for row in rows:
        key = row["slug"]
        alt = (alias_map.get(key) or "").lower()
        in_any = key.lower() in have_slugs or (alt and alt in have_slugs)
        if not in_any and key not in mirror_urls:
            mirrorless_rows.add(key)
            repos.setdefault(key, {"slug": key, "num": row["num"], "status": "mirrorless",
                                   "note": "no public git repo (see repo_sync/MIRRORLESS_24.md)"})
    plan = []
    for row in rows:
        key = row["slug"]
        if key in mirrorless_rows:
            continue
        lrow = ledger.get(key.lower()) or ledger.get((alias_map.get(key) or "").lower()) or {}
        branch = lrow.get("default_branch")
        mirror = mirror_urls.get(key)
        urls = []
        if mirror and "gitlab.com" in mirror:
            base = mirror.removesuffix(".git")
            repo_name = base.rsplit("/", 1)[-1]
            for b in [branch, "main", "master"]:
                if b:
                    urls.append(f"{base}/-/archive/{b}/{repo_name}-{b}.tar.gz")
        else:
            slug = (mirror.split("github.com/")[-1].removesuffix(".git")
                    if mirror and "github.com" in mirror else key)
            for b in [branch, "main", "master"]:
                if b:
                    urls.append(f"https://codeload.github.com/{slug}/tar.gz/refs/heads/{b}")
            urls.append(f"https://codeload.github.com/{slug}/tarball")
        plan.append((row, urls, lrow))

    # small first: quick wins, and a giant repo late cannot block the whole run
    plan.sort(key=lambda item: int((item[2] or {}).get("size_kb") or 0) or 10**9)
    try:
        si, sn = (int(x) for x in args.shard.split("/", 1))
    except ValueError:
        si, sn = 0, 1
    if sn > 1:
        plan = [item for idx, item in enumerate(plan) if idx % sn == si]
    pending = [it for it in plan
               if repos.get(it[0]["slug"], {}).get("status") not in ("ok", "mirrorless")]
    print(f"[snap] rows={len(rows)} pending={len(pending)} done={len(repos)} shard={si}/{sn}")

    done = 0
    for row, urls, lrow in plan:
        if repos.get(row["slug"], {}).get("status") in ("ok", "mirrorless"):
            continue
        if args.limit and done >= args.limit:
            break
        name = row["slug"].replace("/", "__") + ".tar.gz"
        existing = None
        for d in discover_drives():
            for sub in SUBDIRS_SEARCH:
                cand = Path(d) / sub / name
                ok_ex, found = _call_with_timeout(
                    lambda cand=cand: cand.exists() and cand.stat().st_size > 0, 10.0, False)
                if not ok_ex:
                    _DEAD_LETTERS.add(d[0])
                    break
                if found:
                    existing = cand
                    break
            if existing is not None:
                break
        if existing is not None:
            _okst, st_size = _call_with_timeout(lambda: existing.stat().st_size, 10.0, 0)
            _oksh, sh = _call_with_timeout(lambda: sha256(existing), 120.0, "")
            repos[row["slug"]] = {"status": "ok", "path": str(existing),
                                  "bytes": st_size or int((lrow or {}).get("size_kb") or 0) * 1024,
                                  "url": urls[0], "num": row["num"], "sha256": sh or ""}
            done += 1
            continue
        target_dir = None
        for _wait in range(40):
            target_dir = pick_drive()
            if target_dir is not None:
                break
            print("[snap] no usable drive right now — waiting 20s before retry", flush=True)
            time.sleep(20)
            global _DRIVE_CACHE
            _DEAD_LETTERS.clear()
            _FREE_CACHE.clear()
            _DRIVE_CACHE = (0.0, [])
        if target_dir is None:
            print("[snap] no usable drive after retries — stopping cleanly")
            break
        dest = target_dir / name
        t0 = time.time()
        ok, why, total, used = False, "no_url", 0, urls[0]
        for attempt in range(3):
            drive_letter = (str(dest)[0] if dest else "")
            for u in urls:
                ran, result = _call_with_timeout(
                    lambda u=u: download(u, dest), 900.0, None)
                if not ran or result is None:
                    # mount went unresponsive mid-download: abandon and switch drive
                    ok, why, total = False, "mount_hung", 0
                    if drive_letter:
                        _DEAD_LETTERS.add(drive_letter)
                    break
                ok, why, total = result
                used = u
                if ok or (why != "http_404" and why != "http_403"):
                    break
            if ok:
                break
            if "OSError" in why or "err_" in why or why == "mount_hung":
                # flaky cloud mount: wait, try another target dir
                time.sleep(3 * (attempt + 1))
                alt = pick_drive()
                if alt is not None and str(alt) != str(target_dir):
                    target_dir = alt
                    dest = target_dir / name
                continue
            break
        entry = {"slug": row["slug"], "num": row["num"], "url": used,
                 "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "seconds": round(time.time() - t0, 1)}
        if ok:
            _oksha, sha = _call_with_timeout(lambda: sha256(dest), 120.0, "")
            entry.update({"status": "ok", "path": str(dest), "bytes": total,
                          "sha256": sha or "",
                          "branch": lrow.get("default_branch") or "HEAD"})
            done += 1
            print(f"[snap] {row['num']:>3} {row['slug']} {total/1e6:.1f} MB "
                  f"({entry['seconds']}s) -> {target_dir.drive}")
        else:
            entry.update({"status": why, "bytes": total})
            print(f"[snap] {row['num']:>3} {row['slug']} FAILED {why}")
        repos[row["slug"]] = entry
        state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if done % 5 == 0:
            _save_state(state_path, state)

    state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    _save_state(state_path, state)
    _write_report(state)
    ok = sum(1 for v in repos.values() if v.get("status") == "ok")
    print(f"[snap] ok={ok} total={len(repos)} -> {REPORT}")
    return 0


def _write_report(state: dict) -> None:
    repos = state.get("repos", {})
    ok = {k: v for k, v in repos.items() if v.get("status") == "ok"}
    bad = {k: v for k, v in repos.items() if v.get("status") != "ok"}
    total_b = sum(int(v.get("bytes") or 0) for v in ok.values())
    lines = ["# OKTIMAS — 948 list source snapshots", "",
             "Ek repo = ek tar.gz (poore default-branch ka source), cloud drives par.",
             "",
             f"- ok: **{len(ok)}** | failed: **{len(bad)}** | total: {total_b/1e9:.2f} GB",
             f"- Updated: `{state.get('updated')}`", "",
             "Extract: `tar -xzf <drive>:\\OKTIMAS_SNAPSHOTS\\owner__repo.tar.gz -C <dest>`", "",
             "| # | repo | MB | sha256 | file |", "|---|---|---|---|---|"]
    for v in sorted(ok.values(), key=lambda x: int(x.get("num") or 0)):
        lines.append(f"| {v.get('num')} | `{v.get('slug')}` | {int(v.get('bytes') or 0)/1e6:.1f} | "
                     f"`{str(v.get('sha256'))[:12]}` | {v.get('path')} |")
    if bad:
        lines += ["", "## Failures", ""]
        lines += [f"- `{v.get('slug')}` — {v.get('status')}" for v in bad.values()]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())

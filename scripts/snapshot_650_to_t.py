#!/usr/bin/env python3
"""Resume the list-650 source archive on the 1 TB TeraBox drive (T:).

Context (2026-12-23)
--------------------
The 650-list snapshots were first uploaded to the eleven CloudStoreX Google
Drive remotes (15 GB each).  That app was removed and replaced by TeraBox Drive
(1 TB, mounted as T:), so this script writes the same artefacts to the new
primary store, following the house convention already used by the other waves:

    T:\\OKTIMAS_REPOS\\_archives\\<owner>__<repo>.tar.gz    one file per repo
    T:\\OKTIMAS_REPOS\\_archives\\<owner>__<repo>.json      sidecar (url, branch, bytes, licence)

Measured facts this script is built on
--------------------------------------
* TeraBox's rclone mount flaps: "Windows did not confirm the mount within 30 s",
  and a write during a flap fails with WinError 1117/3.  So every write streams
  straight to T: (no local temp — C:/D:/E: have < 1 GB free), is retried after
  waiting for the mount, and is size + gzip verified before it counts.
* `git clone` is unreliable there; one upstream tarball per repo works.
* Ledger `brain/data/empire_batch_650_snapshots.json` is reconciled against
  reality first: a row counts as covered only if the archive is on T: (or a
  clone directory exists on D:/T:), or the row is flag `m` (no public repo).

    python scripts/snapshot_650_to_t.py --dry-run
    python scripts/snapshot_650_to_t.py --workers 2 --max-seconds 1800
    python scripts/snapshot_650_to_t.py --reconcile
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
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650 as ub  # noqa: E402

DEST = Path(r"T:\OKTIMAS_REPOS")
ARCH = DEST / "_archives"
LEDGER = ROOT / "brain" / "data" / "empire_batch_650_snapshots.json"
GH = ROOT / "brain" / "data" / "empire_lesson_650_github.json"
LOCAL_CLONE_DIRS = (Path(r"D:\OKTIMAS_REPOS"), DEST, Path(r"E:\OKTIMAS_REPOS"))
UA = "oktimas-repo-sync"
CHUNK = 512 * 1024


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def save_ledger(rows: dict) -> None:
    ordered = sorted(rows.values(), key=lambda r: int(r.get("num") or 0))
    tmp = LEDGER.with_suffix(".tmp")
    tmp.write_text(json.dumps(ordered, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, LEDGER)


def t_ready() -> bool:
    try:
        return os.path.isdir(str(DEST))
    except OSError:
        return False


def wait_for_t(max_wait: int = 180) -> bool:
    deadline = time.time() + max_wait
    while time.time() < deadline:
        if t_ready():
            return True
        time.sleep(3)
    return False


def license_from_tar(blob: bytes) -> tuple[str, str, str]:
    """Read LICENSE/COPYING straight from the tarball bytes (no extraction)."""
    import io
    import tarfile
    try:
        from scripts.apply_clone_licenses_920 import classify
    except Exception:  # noqa: BLE001
        return "", "", ""
    try:
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
            names = tar.getnames()
            hits = [n for n in names if n.split("/")[-1].upper().startswith(
                ("LICENSE", "COPYING", "LICENCE", "UNLICENSE"))]
            for name in hits[:3]:
                try:
                    member = tar.getmember(name)
                    if member.size > 300_000:
                        continue
                    text = tar.extractfile(member).read().decode("utf-8", "replace")
                except Exception:  # noqa: BLE001
                    continue
                spdx, reason = classify(text)
                if spdx:
                    return name.split("/")[-1], spdx, reason
            return (hits[0].split("/")[-1] if hits else ""), "", "no known licence signature"
    except Exception as exc:  # noqa: BLE001
        return "", "", f"tar error: {exc}"


def branches_for(slug_lower: str, gh: dict) -> list[str]:
    meta = gh.get(slug_lower) or {}
    out: list[str] = []
    default = str(meta.get("default_branch") or "").strip()
    for b in (default, "main", "master"):
        if b and b not in out:
            out.append(b)
    return out


def stream_to_t(slug: str, branch: str, remote: Path, deadline: float,
                timeout: int = 180) -> tuple[int, str, str]:
    """Stream codeload tarball straight to T:; hash + gzip + size verified.

    Returns (bytes_written, sha256_hex, error).  Partial file removed on failure.
    """
    url = f"https://codeload.github.com/{slug}/tar.gz/refs/heads/{branch}"
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                               "Accept": "application/gzip, */*"})
    total = 0
    sha = hashlib.sha256()
    magic_ok = False
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp, open(remote, "wb") as fh:
            first = True
            while True:
                if time.time() > deadline:
                    raise TimeoutError("deadline exceeded")
                chunk = resp.read(CHUNK)
                if not chunk:
                    break
                if first:
                    magic_ok = chunk[:2] == b"\x1f\x8b"
                    first = False
                sha.update(chunk)
                fh.write(chunk)
                total += len(chunk)
            fh.flush()
            os.fsync(fh.fileno())
        if total == 0:
            raise ValueError("empty tarball")
        if not magic_ok:
            raise ValueError("not gzip data")
        time.sleep(0.4)
        if not os.path.exists(remote):
            raise IOError("file vanished after write")
        got = os.path.getsize(remote)
        if got != total:
            raise IOError("size mismatch %d != %d" % (got, total))
        return total, sha.hexdigest(), ""
    except urllib.error.HTTPError as exc:
        try:
            if os.path.exists(remote):
                os.remove(remote)
        except Exception:
            pass
        return 0, "", "http %d" % exc.code
    except Exception as exc:  # noqa: BLE001
        try:
            if os.path.exists(remote):
                os.remove(remote)
        except Exception:
            pass
        return 0, "", "%s: %s" % (type(exc).__name__, str(exc)[:160])


def snapshot_one(row: dict, gh: dict, deadline: float) -> dict:
    """Fetch one repo's source tarball to T:, retrying across mount flaps."""
    slug = row["slug"]
    name = slug.replace("/", "__")
    archive = ARCH / f"{name}.tar.gz"
    sidecar = ARCH / f"{name}.json"
    out = {"slug": slug, "num": row["num"], "name": name}

    last = "unknown"
    for attempt in range(4):
        if not wait_for_t(120):
            return {**out, "status": "failed", "note": "T: mount not reachable"}
        try:
            if archive.exists() and archive.stat().st_size > 0:
                return {**out, "status": "snapshot", "path": str(archive),
                        "bytes": archive.stat().st_size, "note": "already on T:"}
        except OSError:
            pass

        for branch in branches_for(slug.lower(), gh):
            if time.time() > deadline:
                return {**out, "status": "failed", "note": "deadline reached"}
            tmp = archive.with_name(archive.name + ".part")
            total, sha, err = stream_to_t(slug, branch, tmp, deadline)
            if total:
                try:
                    if not t_ready():
                        raise OSError("T: vanished before rename")
                    os.replace(tmp, archive)
                    blob_first = None
                    try:
                        with open(archive, "rb") as fh:
                            blob_first = fh.read(2)
                    except OSError:
                        pass
                    lic_file, spdx, detail = "", "", ""
                    if blob_first == b"\x1f\x8b":
                        try:
                            blob = archive.read_bytes()
                            lic_file, spdx, detail = license_from_tar(blob)
                        except OSError:
                            pass
                    meta = {
                        "slug": slug, "upstream": slug,
                        "url": f"https://codeload.github.com/{slug}/tar.gz/refs/heads/{branch}",
                        "branch": branch, "bytes": total,
                        "sha256": sha,
                        "fetched_at": now(), "kind": "https-tarball-archive",
                        "license_file": lic_file, "license": spdx or "unverified",
                        "license_detail": detail,
                        "note": "single-file source archive; extract with tar -xzf when needed",
                    }
                    try:
                        sidecar.write_text(json.dumps(meta, indent=1), encoding="utf-8")
                    except OSError:
                        pass
                    return {**out, "status": "snapshot", "path": str(archive),
                            "bytes": total, "branch": branch, "sha256": sha,
                            "license": spdx or "unverified"}
                except OSError as exc:
                    last = f"disk write: {exc}"[:160]
                    try:
                        if os.path.exists(tmp):
                            os.remove(tmp)
                    except Exception:
                        pass
                    break  # retry after waiting for the mount
            elif err.startswith("http 404"):
                last = f"http 404 on {branch}"
                continue
            else:
                last = err
                break  # mount/network flap: retry whole repo after waiting
        # if every branch 404'd, no point retrying
        if last.startswith("http 404 on"):
            return {**out, "status": "failed", "note": "404 on every branch tried"}
        # wait for the mount to come back before the next attempt
        wait_for_t(120)
        time.sleep(3)
    return {**out, "status": "failed", "note": last}


def reconcile(ledger: dict, gh: dict) -> tuple[list[dict], dict]:
    """Rebuild the ledger from disk truth; return (todo_rows, counts)."""
    if not wait_for_t(120):
        print("T: mount not reachable — cannot reconcile")
        return [], {}
    try:
        have = {n.lower()[:-7] for n in os.listdir(ARCH) if n.lower().endswith(".tar.gz")}
    except OSError as exc:
        print("cannot list", ARCH, exc)
        return [], {}

    rows = [r for r in ub.repo_rows() if r["flag"] not in ("x", "m")]
    todo: list[dict] = []
    counts = {"on_t": 0, "clone": 0, "mirrorless": 0, "pending": 0}
    for row in rows:
        key = row["slug_lower"]
        name = key.replace("/", "__")
        led = ledger.setdefault(key, {"slug": row["slug"], "num": row["num"]})
        if name in have:
            counts["on_t"] += 1
            led.update({"status": "snapshot", "path": str(ARCH / (name + ".tar.gz")),
                        "note": "present on T:"})
            continue
        clone = None
        for cand in LOCAL_CLONE_DIRS:
            try:
                if (cand / name).is_dir():
                    clone = cand / name
                    break
            except OSError:
                continue
        if clone is not None:
            counts["clone"] += 1
            led.update({"status": "already-on-disk", "path": str(clone)})
            continue
        counts["pending"] += 1
        todo.append(row)
    for row in ub.repo_rows():
        if row["flag"] == "m":
            counts["mirrorless"] += 1
            led = ledger.setdefault(row["slug_lower"], {"slug": row["slug"], "num": row["num"]})
            led.setdefault("note", "no public GitHub repo (flag m)")
            led.setdefault("status", "mirrorless")
    save_ledger(ledger)
    return todo, counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--reconcile", action="store_true", help="rebuild ledger from disk and exit")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--max-seconds", type=int, default=0, help="soft budget for this run (0=all)")
    ap.add_argument("--min-free-gb", type=float, default=2.0)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    gh = {str(k).lower(): v for k, v in load_json(GH, {}).items()}
    ledger = {str(r["slug"]).lower(): r for r in load_json(LEDGER, []) if isinstance(r, dict)}
    todo, counts = reconcile(ledger, gh)
    print(f"reconcile: {counts} | todo: {len(todo)}", flush=True)
    if args.dry_run or args.reconcile:
        for r in todo[:10]:
            print("  PLAN", r["num"], r["slug"], branches_for(r["slug_lower"], gh))
        return 0

    if not todo:
        print("nothing to fetch — archive complete on T:")
        return 0
    if args.limit:
        todo = todo[: args.limit]

    deadline = (time.time() + args.max_seconds) if args.max_seconds else float("inf")
    done = failed = 0
    counts_run: dict[str, int] = {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futs = {pool.submit(snapshot_one, row, gh, deadline): row for row in todo}
        for fut in as_completed(futs):
            row = futs[fut]
            try:
                res = fut.result()
            except Exception as exc:  # noqa: BLE001
                res = {"slug": row["slug"], "num": row["num"], "status": "failed",
                       "note": repr(exc)[:160]}
            key = res["slug"].lower()
            led = ledger.setdefault(key, {"slug": res["slug"], "num": res["num"]})
            led.update({k: v for k, v in res.items() if k not in ("slug", "num", "name")})
            counts_run[res["status"]] = counts_run.get(res["status"], 0) + 1
            if res["status"] == "snapshot":
                done += 1
            else:
                failed += 1
            print(f"[{done + failed}/{len(todo)}] {res['status']:<9} {res['slug']:<45} "
                  f"{res.get('bytes', '')} {res.get('note', '')}", flush=True)
            save_ledger(ledger)
            if time.time() > deadline:
                print("time budget reached — remaining work resumes next run", flush=True)

    print("summary:", counts_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())

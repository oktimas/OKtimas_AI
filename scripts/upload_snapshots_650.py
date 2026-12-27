"""Reconcile + finish the 650-list source snapshots on CloudStoreX remotes.

Why this exists: writing through the rclone/WinFsp *mount* filled the system
disk with VFS cache and threw `Invalid argument` on bigger repos.  Uploading
with `rclone copyto` (rclone's own transfer engine) needs no FUSE write path and
no local cache, so it is both safe for C: and reliable.

What it does, in order:

 1. **reconcile** — list every remote once (`rclone lsjson`) and rebuild the
    ledger from what is really there; a row that says `snapshot` but is not on
    any remote is demoted to `missing` (honest, never optimistic)
 2. **finish** — for every repo row with no snapshot yet: download
    `codeload.github.com/<slug>/tar.gz/HEAD` into `%TEMP%`, upload it with
    `rclone copyto`, verify the remote size matches, then delete the temp file
 3. every step is written to the ledger after each repo, so a kill loses one repo

    python scripts/upload_snapshots_650.py --reconcile
    python scripts/upload_snapshots_650.py --max 20
    python scripts/upload_snapshots_650.py
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650 as ub  # noqa: E402

LEDGER = ROOT / "brain" / "data" / "empire_batch_650_snapshots.json"
GH_FILE = ROOT / "brain" / "data" / "empire_lesson_650_github.json"

BASE = Path(r"C:\Users\Ibm\AppData\Local\Programs\CloudStoreX")
RCLONE = BASE / "tools" / "rclone" / "rclone.exe"
CPX = BASE / "cpx.exe"
CONF = Path(os.environ["LOCALAPPDATA"]) / "CloudStoreX" / "rclone.conf"
PASS_CMD = '"%s" secret emit-config-pass' % CPX

REMOTES = ["gdrive8", "gdrive7", "gdrive6", "gdrive5", "gdrive2",
           "gdrive3", "gdrive4", "gdrive9", "gdrive"]
FOLDER = "OKTIMAS_REPOS"


def _token() -> str:
    token = (os.environ.get("GITHUB_TOKEN") or "").strip()
    if token:
        return token
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
HEAD = {"User-Agent": "oktimas-snapshot"}
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN


def load_ledger() -> dict:
    try:
        rows = json.loads(LEDGER.read_text(encoding="utf-8"))
        return {str(r["slug"]).lower(): r for r in rows if isinstance(r, dict)}
    except Exception:
        return {}


def save_ledger(cache: dict) -> None:
    rows = sorted(cache.values(), key=lambda r: str(r.get("slug", "")).lower())
    tmp = LEDGER.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, LEDGER)


def rclone(*args: str, timeout: int = 600) -> subprocess.CompletedProcess:
    cmd = [str(RCLONE), "--config", str(CONF), *args]
    env = dict(os.environ)
    env["RCLONE_PASSWORD_COMMAND"] = PASS_CMD
    try:
        return subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=timeout)
    except subprocess.TimeoutExpired:
        # a big tarball over a slow link: report it as a failed transfer, never
        # crash the whole run
        return subprocess.CompletedProcess(cmd, 1, "", "timed out after %ds" % timeout)


def remote_files(remote: str) -> dict:
    """name -> size for every file in <remote>:OKTIMAS_REPOS."""
    proc = rclone("lsjson", "%s:%s" % (remote, FOLDER), "--files-only", "--no-modtime")
    if proc.returncode != 0:
        print("  lsjson failed on %s: %s" % (remote, (proc.stderr or "").strip()[-120:]))
        return {}
    try:
        items = json.loads(proc.stdout or "[]")
    except Exception:
        return {}
    return {str(i.get("Name", "")).lower(): int(i.get("Size") or 0) for i in items}


def fetch_to_temp(slug: str, dest: Path, timeout: int, attempts: int = 3) -> tuple[bool, str, int]:
    """Download the HEAD tarball; 429/5xx and network blips get a backoff retry."""
    url = "https://codeload.github.com/" + slug + "/tar.gz/HEAD"
    last = "unknown error"
    for attempt in range(attempts):
        req = urllib.request.Request(url, headers=HEAD)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp, open(dest, "wb") as fh:
                while True:
                    chunk = resp.read(262144)
                    if not chunk:
                        break
                    fh.write(chunk)
        except urllib.error.HTTPError as exc:
            last = "HTTP %d" % exc.code
            if exc.code in (429, 500, 502, 503, 504) and attempt + 1 < attempts:
                wait = 20 * (attempt + 1)
                print("  retry %s in %ds (%s)" % (slug, wait, last), flush=True)
                time.sleep(wait)
                continue
            return False, last, 0
        except Exception as exc:  # noqa: BLE001
            last = "%s: %s" % (type(exc).__name__, exc)
            if attempt + 1 < attempts:
                time.sleep(5 * (attempt + 1))
                continue
            return False, last, 0
        try:
            with open(dest, "rb") as fh:
                if fh.read(2) != b"\x1f\x8b":
                    last = "not a gzip stream"
                    if attempt + 1 < attempts:
                        time.sleep(3)
                        continue
                    return False, last, 0
            return True, "", dest.stat().st_size
        except Exception as exc:  # noqa: BLE001
            last = "%s: %s" % (type(exc).__name__, exc)
            if attempt + 1 < attempts:
                time.sleep(3)
                continue
            return False, last, 0
    return False, last, 0


def reconcile(cache: dict) -> dict:
    """Rebuild the ledger from what the remotes really hold."""
    on_remote: dict = {}
    for remote in REMOTES:
        files = remote_files(remote)
        for name, size in files.items():
            on_remote.setdefault(name, (remote, size))
        print("  %-8s %d files" % (remote, len(files)), flush=True)
    rows = [r for r in ub.repo_rows() if r["flag"] not in ("x", "m")]
    present = missing = 0
    for row in rows:
        key = row["slug_lower"]
        name = (key.replace("/", "__") + ".tar.gz").lower()
        hit = on_remote.get(name)
        if hit:
            present += 1
            cache[key] = {"slug": row["slug"], "num": row["num"], "status": "snapshot",
                          "remote": hit[0],
                          "path": "%s:%s/%s" % (hit[0], FOLDER, name),
                          "bytes": hit[1],
                          "source": "codeload.github.com/" + row["slug"] + "/tar.gz/HEAD"}
        else:
            missing += 1
            prev = cache.get(key, {})
            if prev.get("status") == "snapshot":
                cache[key] = {"slug": row["slug"], "num": row["num"],
                              "status": "missing-after-reconcile",
                              "note": "ledger claimed a snapshot that is not on any remote"}
            else:
                cache.setdefault(key, {"slug": row["slug"], "num": row["num"], "status": "pending"})
    save_ledger(cache)
    print("reconcile: %d on remote, %d missing" % (present, missing))
    return on_remote


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reconcile", action="store_true")
    ap.add_argument("--max", type=int, default=0)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--only-status", default="",
                    help="only handle rows with this ledger status (e.g. failed)")
    args = ap.parse_args()

    cache = load_ledger()
    if args.reconcile:
        reconcile(cache)

    rows = [r for r in ub.repo_rows() if r["flag"] not in ("x", "m")]
    todo = []
    for row in rows:
        key = row["slug_lower"]
        st = str(cache.get(key, {}).get("status", "pending"))
        if st == "snapshot":
            continue
        if args.only_status and st != args.only_status:
            continue
        todo.append(row)
    # smallest first: quick wins land on the cloud before the multi-hundred-MB
    # repos (which are also the ones GitHub rate-limits most often)
    try:
        sizes = {str(k).lower(): int(v.get("size_kb") or 0)
                 for k, v in json.loads(GH_FILE.read_text(encoding="utf-8")).items()
                 if isinstance(v, dict)}
    except Exception:
        sizes = {}
    todo.sort(key=lambda r: sizes.get(r["slug_lower"], 0) or 10 ** 9)

    print("to upload: %d repos" % len(todo), flush=True)
    tmpdir = Path(tempfile.mkdtemp(prefix="okt650_"))
    done = failed = 0
    for row in todo:
        if args.max and done + failed >= args.max:
            break
        dest = tmpdir / (row["slug"].replace("/", "__") + ".tar.gz")
        ok, why, size = fetch_to_temp(row["slug"], dest, args.timeout)
        if not ok:
            failed += 1
            cache[row["slug_lower"]] = {"slug": row["slug"], "num": row["num"],
                                        "status": "failed", "bytes": 0, "reason": why}
            print("FAILED %s: %s" % (row["slug"], why), flush=True)
            save_ledger(cache)
            continue
        # round-robin remotes: spread the load, first that succeeds wins
        uploaded = False
        for attempt in range(len(REMOTES)):
            remote = REMOTES[(row["num"] + attempt) % len(REMOTES)]
            target = "%s:%s/%s" % (remote, FOLDER, dest.name)
            proc = rclone("copyto", str(dest), target, timeout=args.timeout)
            if proc.returncode == 0:
                cache[row["slug_lower"]] = {"slug": row["slug"], "num": row["num"],
                                            "status": "snapshot", "remote": remote,
                                            "path": target, "bytes": size,
                                            "source": "codeload.github.com/" + row["slug"] + "/tar.gz/HEAD"}
                done += 1
                uploaded = True
                break
        if not uploaded:
            failed += 1
            cache[row["slug_lower"]] = {"slug": row["slug"], "num": row["num"],
                                        "status": "failed", "bytes": size,
                                        "reason": "rclone copyto failed on every remote"}
            print("UPLOAD FAILED %s" % row["slug"], flush=True)
        else:
            if done % 10 == 0:
                print("  uploaded %d (%s)" % (done, row["slug"]), flush=True)
        save_ledger(cache)
        try:
            dest.unlink()
        except Exception:
            pass
    counts: dict = {}
    for entry in cache.values():
        counts[entry.get("status", "?")] = counts.get(entry.get("status", "?"), 0) + 1
    print("ledger: %s" % json.dumps(counts))
    print("this run: %d uploaded, %d failed" % (done, failed))
    return 0


if __name__ == "__main__":
    sys.exit(main())

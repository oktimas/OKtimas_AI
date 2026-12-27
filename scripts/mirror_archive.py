#!/usr/bin/env python3
"""Mirror canon repos as source archives, for drives that hate many small files.

Why not git clone here: the USB is FAT32. A shallow clone writes thousands of
tiny files and it managed 3 repositories in 90 minutes. A repository archive is a
SINGLE compressed file, which FAT32 handles at normal speed, and it is also
smaller on disk than a checkout.

Each repo is fetched from codeload:
    https://codeload.github.com/<owner>/<repo>/tar.gz/refs/heads/<branch>
trying the usual branch names. The archive is named <owner>__<name>.tar.gz.

A manifest records what succeeded, what was already present, and which repos are
unavailable upstream (404/private), so the list can be audited later.

Usage:
    python scripts/mirror_archive.py --specs docs/canon_snapshot_2026-12-10.json --dry-run
    python scripts/mirror_archive.py --specs docs/canon_snapshot_2026-12-10.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.request

LOG = r"D:\oktimas_scratch\archive_log.txt"
BRANCHES = ("main", "master", "develop", "dev", "trunk", "stable", "default")
MAX_ARCHIVE_BYTES = 500 * 1024 * 1024   # this corpus has big AI repos; ~133 GB is available
MAX_SECONDS_PER_REPO = 150             # fast pass: big repos are recorded and retried later


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def safe(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


def load_slugs(specs: str) -> list[str]:
    rows = json.load(open(specs, encoding="utf-8"))
    out, seen = [], set()
    for r in rows:
        s = str(r.get("slug") or "").strip()
        if "/" in s and s not in seen:
            seen.add(s)
            out.append(s)
    return sorted(out)


def default_branch(slug: str, timeout: int = 30) -> tuple[str, str]:
    """Ask the GitHub API for the default branch. Returns (branch, status)."""
    url = f"https://api.github.com/repos/{slug}"
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "oktimas-mirror/1.0", "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        return str(data.get("default_branch") or ""), "ok"
    except urllib.error.HTTPError as exc:
        return "", f"HTTP {exc.code}"
    except Exception as exc:  # noqa: BLE001
        return "", f"{type(exc).__name__}"


def fetch(slug: str, dest: str, timeout: int = 120) -> tuple[str, str]:
    """Download one repo archive. Returns (status, detail)."""
    target = os.path.join(dest, safe(slug) + ".tar.gz")
    if os.path.isfile(target) and os.path.getsize(target) > 1024:
        return "present", ""
    tmp = target + ".part"
    last = ""
    tried: list[str] = []
    started = time.time()
    branches = list(BRANCHES)
    aborted = False
    api_status = ""
    for branch in branches:
        url = f"https://codeload.github.com/{slug}/tar.gz/refs/heads/{branch}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "oktimas-mirror/1.0"})
            written = 0
            with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, "wb") as fh:
                while True:
                    if time.time() - started > MAX_SECONDS_PER_REPO:
                        last = f"aborted after {MAX_SECONDS_PER_REPO}s"
                        aborted = True
                        break
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    written += len(chunk)
                    if written > MAX_ARCHIVE_BYTES:
                        last = f"too large (> {MAX_ARCHIVE_BYTES // (1024 * 1024)} MB)"
                        aborted = True
                        break
                    fh.write(chunk)
            if aborted:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
                return "skipped", last
            size = os.path.getsize(tmp)
            if size < 512:
                os.remove(tmp)
                last = "empty archive"
                continue
            os.replace(tmp, target)
            return "downloaded", f"{size / (1024 ** 2):.1f} MB"
        except urllib.error.HTTPError as exc:
            last = f"HTTP {exc.code}"
            tried.append(str(exc.code))
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = str(exc)[:100]
        except Exception as exc:  # noqa: BLE001
            # http.client.IncompleteRead is not an OSError, and one flaky
            # response used to kill the whole run.
            last = f"{type(exc).__name__}: {str(exc)[:90]}"
        if time.time() - started > MAX_SECONDS_PER_REPO:
            try:
                os.remove(tmp)
            except OSError:
                pass
            return "skipped", f"aborted after {MAX_SECONDS_PER_REPO}s"

    # Every guessed branch failed. Ask the API which branch this repo really has
    # before declaring it unavailable — plenty of repos use none of main/master.
    if all(t == "404" for t in tried) and tried:
        branch, api_status = default_branch(slug, timeout=min(30, timeout))
        if branch and branch not in branches:
            url = f"https://codeload.github.com/{slug}/tar.gz/refs/heads/{branch}"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "oktimas-mirror/1.0"})
                with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, "wb") as fh:
                    while True:
                        chunk = resp.read(1 << 20)
                        if not chunk:
                            break
                        fh.write(chunk)
                if os.path.getsize(tmp) >= 512:
                    os.replace(tmp, target)
                    return "downloaded", f"branch {branch}"
                os.remove(tmp)
            except Exception as exc:  # noqa: BLE001
                last = f"{type(exc).__name__}: {str(exc)[:80]}"

    try:
        if os.path.isfile(tmp):
            os.remove(tmp)
    except OSError:
        pass
    # 403 is as likely to be rate limiting as a real permission problem, so only
    # 404/451 (or an API 404) are recorded as gone for good. Anything else is
    # left as "failed" and retried on the next run.
    unavailable = last in ("HTTP 404", "HTTP 451") or api_status == "HTTP 404"
    return ("unavailable" if unavailable else "failed"), (last or api_status)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs", required=True)
    ap.add_argument("--dest", default=r"F:\AGENT_ARCHIVES",
                    help="destination root, or a comma-separated list of roots; "
                         "existing archives in ANY root are respected and new ones "
                         "go to the first root with enough free space")
    ap.add_argument("--min-free-gb", type=float, default=0.5)
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    roots = [r.strip() for r in str(args.dest).split(",") if r.strip()]
    live_roots = []
    for r in roots:
        try:
            os.makedirs(r, exist_ok=True)
            live_roots.append(r)
        except OSError:
            # a cloud volume that is not currently mounted must not kill the run
            continue
    roots = live_roots
    if not roots:
        log("no writable destination root is mounted")
        return 1
    slugs = load_slugs(args.specs)

    # An archive counts as present when ANY root already holds it, so switching
    # to a fresh drive never re-downloads what is already mirrored.
    have: set[str] = set()
    for r in roots:
        try:
            have |= {f[:-7] for f in os.listdir(r) if f.endswith(".tar.gz")}
        except OSError:
            pass

    def writable_root() -> str | None:
        for r in roots:
            try:
                if shutil.disk_usage(r).free / (1024 ** 3) >= args.min_free_gb:
                    return r
            except OSError:
                continue
        return None

    dead_file = os.path.join(roots[0], "_unavailable.json")
    skip_file = os.path.join(roots[0], "_skipped.json")
    dead: dict[str, str] = {}
    skipped: dict[str, str] = {}
    for r in roots:
        for name, target in (("_unavailable.json", dead), ("_skipped.json", skipped)):
            cand = os.path.join(r, name)
            if os.path.isfile(cand):
                try:
                    target.update(json.load(open(cand, encoding="utf-8")))
                except (OSError, ValueError):
                    pass

    retry_skipped = "--retry-skipped" in sys.argv
    # A repo marked dead because of a transient 404 must be testable again:
    # measured false positives (imagej/imagej2 returned 200 + default_branch main
    # on the API and downloaded fine on a retry).
    retry_dead = "--retry-dead" in sys.argv
    missing = [s for s in slugs
               if safe(s) not in have and (retry_dead or s not in dead)
               and (retry_skipped or s not in skipped)]
    # Processing the canon alphabetically parks the run on clusters of huge repos
    # (apollo, ardupilot, ...), each burning the whole time budget. A stable
    # shuffle spreads the cheap repositories across the run instead.
    if "--no-shuffle" not in sys.argv:
        missing.sort(key=lambda s: __import__("hashlib").md5(s.encode()).hexdigest())
    free_txt = ", ".join(f"{r}={shutil.disk_usage(r).free / (1024 ** 3):.1f}GB" for r in roots)
    log(f"canon={len(slugs)} already={len(slugs) - len(missing) - len(dead)} "
        f"known_dead={len(dead)} missing={len(missing)} roots=[{free_txt}]")

    if args.dry_run:
        log(f"DRY RUN — would download {len(missing)} archives")
        return 0

    counts: dict[str, int] = {}
    done = 0
    for slug in (missing[: args.limit] if args.limit else missing):
        dest = writable_root()
        if not dest:
            log("STOP: no destination root has enough free space")
            break
        status, detail = fetch(slug, dest, args.timeout)
        counts[status] = counts.get(status, 0) + 1
        done += 1
        if status == "unavailable":
            dead[slug] = detail or "unavailable"
            log(f"[{done}] n/a  {slug}  {detail}")
        elif status == "skipped":
            skipped[slug] = detail or "skipped"
            log(f"[{done}] skip {slug}  {detail}")
        elif status == "downloaded":
            dead.pop(slug, None)
            skipped.pop(slug, None)
            log(f"[{done}] ok   {slug}  {detail}")
        elif status != "present":
            log(f"[{done}] {status} {slug}  {detail}")
        if done % 20 == 0:
            for path, data in ((dead_file, dead), (skip_file, skipped)):
                try:
                    with open(path, "w", encoding="utf-8") as fh:
                        json.dump(data, fh, indent=1, ensure_ascii=False)
                except OSError:
                    pass
            log(f"checkpoint {done} — {counts} dead={len(dead)} skipped={len(skipped)}")

    for path, data in ((dead_file, dead), (skip_file, skipped)):
        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(data, fh, indent=1, ensure_ascii=False)
        except OSError:
            pass
    log(f"done: {counts} known_dead={len(dead)} skipped={len(skipped)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

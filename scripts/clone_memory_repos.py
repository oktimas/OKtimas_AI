# Clone memory-repo list into repos/memory/ — verify, shallow clone, disk guard, CSV log.
import csv
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import json
from concurrent.futures import ThreadPoolExecutor

PROJECT = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI"
SRC_LIST = r"C:\Users\Ibm\.zcode\tmp\paste-attachments\2026-12-07\pasted-text-20261207-033559-86a40f88.txt"
DEST = os.environ.get("CLONEMEM_TARGET", os.path.join(PROJECT, "repos", "memory"))
LOG = os.path.join(DEST, "_clone_status.csv")
import os as _os
MIN_FREE_MB = int(_os.environ.get('CLONEMEM_MIN_FREE_MB', '150'))  # env-overridable guard (Hassan: disk ki fikar na karo)
# 15GB chunk rule (Hassan 2026-12-20): har round max CLONEMEM_CHUNK_BUDGET_GB
CHUNK_BUDGET_BYTES = int(_os.environ.get("CLONEMEM_CHUNK_BUDGET_GB", "15")) * 2**30
CLONE_WORKERS = 4
VERIFY_WORKERS = 12

os.makedirs(DEST, exist_ok=True)

# Never let git prompt for credentials (hangs on nonexistent repos)
GIT_ENV = {
    **os.environ,
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_ASKPASS": "echo",
    "GCM_INTERACTIVE": "never",
    "GIT_CONFIG_COUNT": "1",
    "GIT_CONFIG_KEY_0": "credential.interactive",
    "GIT_CONFIG_VALUE_0": "false",
}


_CHUNK_USED = [0]
def _dir_size(path):
    total = 0
    for r, ds, fs in os.walk(path):
        for f in fs:
            try: total += os.path.getsize(os.path.join(r, f))
            except OSError: pass
    return total

def _chunk_used():
    return _CHUNK_USED[0]

def free_mb(drive=None):
    usage = shutil.disk_usage(drive or "C:\\")
    return usage.free // (1024 * 1024)


def extract_urls():
    urls, seen = [], set()
    for r in open(SRC_LIST, encoding="utf-8").read().splitlines():
        for p in r.split(","):
            if "github.com" not in p:
                continue
            p = p.strip().strip('"')
            m = re.match(r"github\.com/([^/]+/[^/]+)", p)
            if not m:
                continue
            slug = m.group(1).strip("/")
            low = slug.lower()
            if low not in seen:
                seen.add(low)
                urls.append(slug)
    return urls


def repo_dir(slug):
    return os.path.join(DEST, slug.replace("/", "__"))


def verify(slug):
    """Return (slug, exists: bool)."""
    try:
        r = subprocess.run(
            ["git", "ls-remote", "--exit-code", f"https://github.com/{slug}", "HEAD"],
            capture_output=True, timeout=30, env=GIT_ENV,
        )
        return slug, r.returncode == 0
    except Exception:
        return slug, False


def clone(slug):
    d = repo_dir(slug)
    if os.path.isdir(d) and os.path.isdir(os.path.join(d, ".git")):
        return slug, "already-cloned", ""
    if free_mb(DEST[:2] + chr(92)) < MIN_FREE_MB or _chunk_used() > CHUNK_BUDGET_BYTES:
        why = ("chunk-budget %.1fGB/%dGB used" % (_CHUNK_USED[0] / 2**30,
               int(os.environ.get("CLONEMEM_CHUNK_BUDGET_GB", "15")))
               if _chunk_used() > CHUNK_BUDGET_BYTES
               else f"free={free_mb()}MB")
        return slug, "skipped-low-disk", why
    shutil.rmtree(d, ignore_errors=True)  # remove leftover empty/partial dirs
    try:
        r = subprocess.run(
            ["git", "clone", "--depth", "1", "--quiet",
             f"https://github.com/{slug}", d],
            capture_output=True, timeout=int(os.environ.get("CLONEMEM_TIMEOUT_S", "900")), env=GIT_ENV,
        )
        if r.returncode == 0:
            _CHUNK_USED[0] += _dir_size(d)
            return slug, "cloned", ""
        err = r.stderr.decode(errors="replace").strip()[:200]
        shutil.rmtree(d, ignore_errors=True)
        return slug, "clone-failed", err
    except subprocess.TimeoutExpired:
        shutil.rmtree(d, ignore_errors=True)
        return slug, "clone-timeout", ""
    except Exception as e:
        shutil.rmtree(d, ignore_errors=True)
        return slug, "error", str(e)[:200]


def main():
    urls = extract_urls()
    print(f"unique repos: {len(urls)}", flush=True)

    # Pass 1: verify existence in parallel
    results = {}
    n = 0
    with ThreadPoolExecutor(VERIFY_WORKERS) as ex:
        for slug, ok in ex.map(verify, urls):
            results[slug] = ok
            n += 1
            if n % 25 == 0:
                print(f"verify progress: {n}/{len(urls)}", flush=True)
    existing = [s for s in urls if results[s]]
    missing = [s for s in urls if not results[s]]
    print(f"verified: {len(existing)} exist, {len(missing)} not found", flush=True)

    # Pass 2: clone in parallel
    done = []
    with ThreadPoolExecutor(CLONE_WORKERS) as ex:
        for res in ex.map(clone, existing):
            done.append(res)
            if len(done) % 25 == 0:
                print(f"progress: {len(done)}/{len(existing)}", flush=True)

    # Write log
    with open(LOG, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["slug", "status", "note"])
        for res in done:
            w.writerow(res)
        for s in missing:
            w.writerow([s, "not-found-on-github", ""])

    counts = {}
    for _, status, _ in done:
        counts[status] = counts.get(status, 0) + 1
    print(json.dumps(counts, indent=2), flush=True)
    print(f"free disk at end: {free_mb()}MB", flush=True)


if __name__ == "__main__":
    main()

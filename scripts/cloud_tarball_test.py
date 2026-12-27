# -*- coding: utf-8 -*-
"""Test cloud storage with a Python tarball download + extract.

Usage: python scripts/cloud_tarball_test.py owner/repo Y:\
"""
import os
import sys
import tarfile
import time
import urllib.request

repo, drive = sys.argv[1], sys.argv[2]
name = repo.split("/")[-1]
urls = [
    "https://codeload.github.com/%s/tar.gz/refs/heads/main" % repo,
    "https://codeload.github.com/%s/tar.gz/refs/heads/master" % repo,
]
out = os.path.join(drive, name + ".tar.gz")
for url in urls:
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        print("downloaded %s bytes in %.1fs" % (len(data), time.time() - t0), flush=True)
        with open(out, "wb") as fh:
            fh.write(data)
        print("wrote", out, flush=True)
        ext = os.path.join(drive, name + "_src")
        os.makedirs(ext, exist_ok=True)
        t1 = time.time()
        with tarfile.open(out, "r:gz") as tar:
            tar.extractall(ext)
        count = sum(len(f) for _, _, f in os.walk(ext))
        print("extracted %d files in %.1fs -> %s" % (count, time.time() - t1, ext))
        break
    except Exception as exc:  # noqa: BLE001
        print("attempt failed:", type(exc).__name__, str(exc)[:120], flush=True)

# -*- coding: utf-8 -*-
"""Root scratch cleanup — logs/outs/errs ko `_archive/` me move karo (reversible).

Kyun
    2026-12-17 audit: root me 86 scratch files (40 .log, 30 .err, 5 .out, ...)
    pade the. Ye root ko ganda karte hain aur "kaun sa file asli hai" ka sawal
    khada karte hain.

Safety
    * **delete nahi — move**: `_archive/root_scratch_<date>/`
    * manifest (`manifest.json`) me har file ka sha256 + original path
    * `--restore` se sab wapas apni jagah
    * `--dry-run` default

Usage
  python scripts/cleanup_root_scratch.py                 # dry-run
  python scripts/cleanup_root_scratch.py --apply
  python scripts/cleanup_root_scratch.py --restore _archive/root_scratch_2026-12-17
"""
import argparse
import hashlib
import json
import os
import shutil
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = {"__init__.py", "conftest.py", "main.py", "setup.py"}
PATTERNS = (".log", ".out", ".err", ".tmp")
PREFIXES = ("_runner", "_fetch_last", "_probe_writers", "_repair_integrity",
            "_audit", "_missing_ops", "_redpanda", "_final_verify", "_retry_cardonly")


def is_scratch(name):
    if name in KEEP:
        return False
    if name.endswith(PATTERNS):
        return True
    return name.startswith(PREFIXES)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--restore", default="")
    ap.add_argument("--archive", default=os.path.join(
        ROOT, "_archive", "root_scratch_" + time.strftime("%Y-%m-%d")))
    args = ap.parse_args()

    if args.restore:
        manifest = os.path.join(args.restore, "manifest.json")
        with open(manifest, encoding="utf-8") as fh:
            data = json.load(fh)
        restored = 0
        for rec in data["files"]:
            src = os.path.join(args.restore, rec["archived_as"])
            dst = os.path.join(ROOT, rec["name"])
            if os.path.exists(src) and not os.path.exists(dst):
                shutil.move(src, dst)
                restored += 1
        print("restored %d/%d files" % (restored, len(data["files"])))
        return 0

    files = sorted(f for f in os.listdir(ROOT)
                   if os.path.isfile(os.path.join(ROOT, f)) and is_scratch(f))
    total = sum(os.path.getsize(os.path.join(ROOT, f)) for f in files)
    print("scratch files: %d (%.1f MB)" % (len(files), total / 2 ** 20))
    for name in files[:12]:
        print("  ", name)
    if len(files) > 12:
        print("   ... %d more" % (len(files) - 12))
    if not args.apply:
        print("dry-run: kuch move nahi hua (--apply chalao)")
        return 0
    os.makedirs(args.archive, exist_ok=True)
    manifest = {"archived_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                "archive": args.archive, "files": []}
    moved = 0
    for name in files:
        src = os.path.join(ROOT, name)
        rec = {"name": name, "sha256": sha256(src),
               "bytes": os.path.getsize(src),
               "archived_as": name, "original": src}
        shutil.move(src, os.path.join(args.archive, name))
        manifest["files"].append(rec)
        moved += 1
    with open(os.path.join(args.archive, "manifest.json"), "w",
              encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
    print("moved %d files -> %s" % (moved, args.archive))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

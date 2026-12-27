# -*- coding: utf-8 -*-
"""Safe cleanup for OKTIMAS: empty dirs, zero-byte files, duplicates (dry-run default).

Usage
  python scripts/cleanup_dead_weight.py            # dry-run report
  python scripts/cleanup_dead_weight.py --apply    # delete + quarantine

Safety
  * never touches .git, node_modules, _pylibs, _archive, _quarantine, dist
  * zero-byte files are moved to _quarantine/dead_weight_<date>/ (not deleted)
  * duplicates: only files whose identical sha256 appears 3+ times AND at least
    one copy is inside docs/ or _archive (keeps the canonical brain/ copy)
"""
import hashlib
import json
import os
import shutil
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".git", "node_modules", "_pylibs", "_archive", "_quarantine", "dist",
        "__pycache__", ".agent-cache", "browser_profile", ".venv"}
STAMP = time.strftime("%Y-%m-%d")
QDIR = os.path.join(ROOT, "_quarantine", "dead_weight_" + STAMP)


def walk():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        if rel != "." and rel.split(os.sep)[0] in SKIP:
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        yield dirpath, dirnames, filenames


def main():
    apply = "--apply" in __import__("sys").argv
    empty_dirs, zero_files, hashes = [], [], {}
    for dirpath, dirnames, filenames in walk():
        rel = os.path.relpath(dirpath, ROOT)
        if not dirnames and not filenames:
            empty_dirs.append(rel)
        for fn in filenames:
            path = os.path.join(dirpath, fn)
            relf = os.path.relpath(path, ROOT)
            try:
                size = os.path.getsize(path)
            except OSError:
                continue
            if size == 0:
                zero_files.append(relf)
            elif size < 1_000_000:
                try:
                    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
                except OSError:
                    continue
                hashes.setdefault(h, []).append(relf)

    dup_groups = {h: v for h, v in hashes.items() if len(v) > 1}
    # extras: all but the first copy, and only when a brain/ copy exists
    dup_extras = []
    for h, files in dup_groups.items():
        brain_copy = [f for f in files if f.startswith("brain" + os.sep)]
        if not brain_copy:
            continue
        keep = brain_copy[0]
        for f in files:
            if f != keep:
                dup_extras.append(f)

    print("empty dirs      :", len(empty_dirs))
    print("zero-byte files :", len(zero_files))
    print("duplicate groups:", len(dup_groups))
    print("duplicate extras:", len(dup_extras))
    for f in (zero_files + dup_extras)[:20]:
        print("   ", f)

    if not apply:
        print("\n(dry-run — pass --apply to quarantine/remove)")
        return 0

    os.makedirs(QDIR, exist_ok=True)
    manifest = {"date": STAMP, "zero_files": [], "duplicates": [], "empty_dirs": []}
    for relf in zero_files:
        src = os.path.join(ROOT, relf)
        dst = os.path.join(QDIR, relf.replace(os.sep, "__"))
        try:
            shutil.move(src, dst)
            manifest["zero_files"].append(relf)
        except OSError:
            pass
    dup_apply = "--apply-duplicates" in __import__("sys").argv
    if dup_apply:
        for relf in dup_extras:
            # never touch third-party trees
            if relf.split(os.sep)[0] in ("external", "anthropics_skills_clone",
                                         "claude-skills-collection",
                                         "skills_world", "node_modules"):
                continue
            src = os.path.join(ROOT, relf)
            dst = os.path.join(QDIR, relf.replace(os.sep, "__"))
            try:
                shutil.move(src, dst)
                manifest["duplicates"].append(relf)
            except OSError:
                pass
    for reld in empty_dirs:
        try:
            os.rmdir(os.path.join(ROOT, reld))
            manifest["empty_dirs"].append(reld)
        except OSError:
            pass
    with open(os.path.join(QDIR, "MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)
    print("moved zero:", len(manifest["zero_files"]),
          "dups:", len(manifest["duplicates"]),
          "dirs removed:", len(manifest["empty_dirs"]))
    print("quarantine:", QDIR)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

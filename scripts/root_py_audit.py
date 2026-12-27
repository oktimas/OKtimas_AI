# -*- coding: utf-8 -*-
"""Root-level .py audit: kaun sa root module kahin import/reference hota hai?

Kyun
    2026-12-18: root me **334 .py** files padi hain (project convention: ~67).
    Bharosa se delete karne se pehle: har file ka naam poore repo (brain/,
    scripts/, tests/, main.py, root .pyw) me dhoonda jata hai.

Output
    docs/ROOT_PY_AUDIT_<date>.md  — referenced / unreferenced tables
    --apply  -> unreferenced files `_archive/root_py_<date>/` me move + manifest
    --restore <dir>

Usage
  python scripts/root_py_audit.py                # dry-run report
  python scripts/root_py_audit.py --apply
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN_DIRS = ["brain", "scripts", "tests", "monitoring", "communication", "api",
             "security", "reliability", "retrieval", "tools", "lib"]
SKIP_ROOT = {"setup.py", "conftest.py"}
IMPORT_RX = re.compile(r"^\s*(?:from\s+([\w\.]+)\s+import|import\s+([\w\.]+))", re.M)
PY_MENTION_RX = re.compile(r"([\w\-.]+\.py)\b")


def root_py():
    return sorted(f for f in os.listdir(ROOT)
                  if os.path.isfile(os.path.join(ROOT, f)) and f.endswith(".py")
                  and f not in SKIP_ROOT)


def collect_names():
    """Repo ke imports + filename mentions (bounded dirs)."""
    names = set()
    mentions = set()
    targets = []
    for d in SCAN_DIRS:
        base = os.path.join(ROOT, d)
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [x for x in dirnames
                           if x not in {".git", "__pycache__", "node_modules",
                                        "_archive", "vendor"}]
            for f in filenames:
                if f.endswith(".py"):
                    targets.append(os.path.join(dirpath, f))
    for extra in ("main.py", "OKTIMAS_Desktop.pyw", "always_on.pyw",
                  "dashboard_run.pyw"):
        p = os.path.join(ROOT, extra)
        if os.path.isfile(p):
            targets.append(p)
    for path in targets:
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read(400_000)
        except OSError:
            continue
        for m in IMPORT_RX.finditer(text):
            mod = (m.group(1) or m.group(2) or "").strip()
            if not mod:
                continue
            names.add(mod.split(".")[0])
            names.add(mod)
        for m in PY_MENTION_RX.finditer(text):
            mentions.add(m.group(1))
    return names, mentions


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
    args = ap.parse_args()
    date = time.strftime("%Y-%m-%d")
    archive = os.path.join(ROOT, "_archive", "root_py_" + date)

    if args.restore:
        with open(os.path.join(args.restore, "manifest.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        n = 0
        for rec in data["files"]:
            src = os.path.join(args.restore, rec["name"])
            dst = os.path.join(ROOT, rec["name"])
            if os.path.exists(src) and not os.path.exists(dst):
                shutil.move(src, dst)
                n += 1
        print("restored %d/%d" % (n, len(data["files"])))
        return 0

    files = root_py()
    names, mentions = collect_names()
    referenced, unreferenced = [], []
    for name in files:
        stem = name[:-3]
        hit = stem in names or name in mentions
        (referenced if hit else unreferenced).append(name)

    lines = ["# Root .py audit — %s" % date, "",
             "root .py: **%d** · referenced: **%d** · unreferenced: **%d**"
             % (len(files), len(referenced), len(unreferenced)), "",
             "## Referenced (rakhe gaye)", ""]
    lines += ["- `%s`" % f for f in referenced]
    lines += ["", "## Unreferenced (archive candidates)", ""]
    lines += ["- `%s`" % f for f in unreferenced]
    out = os.path.join(ROOT, "docs", "ROOT_PY_AUDIT_%s.md" % date)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("root .py=%d referenced=%d unreferenced=%d -> %s"
          % (len(files), len(referenced), len(unreferenced), out))
    if not args.apply:
        print("dry-run (--apply se move hoga)")
        return 0
    if not unreferenced:
        print("nothing to move")
        return 0
    os.makedirs(archive, exist_ok=True)
    manifest = {"archived_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "files": []}
    moved = 0
    for name in unreferenced:
        src = os.path.join(ROOT, name)
        rec = {"name": name, "sha256": sha256(src),
               "bytes": os.path.getsize(src)}
        shutil.move(src, os.path.join(archive, name))
        manifest["files"].append(rec)
        moved += 1
    with open(os.path.join(archive, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
    print("moved %d -> %s" % (moved, archive))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

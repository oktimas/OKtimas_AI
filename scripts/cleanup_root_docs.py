# -*- coding: utf-8 -*-
"""Root docs cleanup: stale summaries / probe txt -> `_archive/root_docs_<date>/`.

Kyun
    2026-12-18 audit: root me 31 .md + 14 .txt pade the — jinme se kai purane
    session summaries (`FINAL_SUMMARY.md`, `INTEGRATION_SUMMARY.md`, …) aur probe
    outputs (`finicity_*.txt`, `audit_out.txt`) the. Ye `docs/` me duplicate
    history hain aur root ko confusing banate hain.

Safety
    * delete nahi, **move** + `manifest.json` (sha256) → `--restore` se wapas
    * allowlist: core files (README/AGENTS/ARCHITECTURE/…) root par rehte hain

Usage
  python scripts/cleanup_root_docs.py            # dry-run
  python scripts/cleanup_root_docs.py --apply
  python scripts/cleanup_root_docs.py --restore _archive/root_docs_2026-12-18
"""
import argparse
import hashlib
import json
import os
import shutil
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = {
    "AGENTS.md", "README.md", "ARCHITECTURE.md", "CAPABILITIES.md",
    "CHANGELOG.md", "REQUIREMENTS.md", "IMPORTANT_NOTE.md", "MASTER_PROMPT.md",
    "SECURITY_CHECKLIST.md", "requirements.txt", "requirements.lock.txt",
}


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
    archive = os.path.join(ROOT, "_archive",
                           "root_docs_" + time.strftime("%Y-%m-%d"))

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

    files = sorted(f for f in os.listdir(ROOT)
                   if os.path.isfile(os.path.join(ROOT, f))
                   and f.endswith((".md", ".txt")) and f not in KEEP)
    print("archive candidates: %d" % len(files))
    for f in files[:15]:
        print("  ", f)
    if len(files) > 15:
        print("   ... %d more" % (len(files) - 15))
    if not args.apply:
        print("dry-run (--apply se move hoga)")
        return 0
    os.makedirs(archive, exist_ok=True)
    manifest = {"archived_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "files": []}
    for name in files:
        src = os.path.join(ROOT, name)
        manifest["files"].append({"name": name, "bytes": os.path.getsize(src),
                                  "sha256": sha256(src)})
        shutil.move(src, os.path.join(archive, name))
    with open(os.path.join(archive, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
    print("moved %d -> %s" % (len(files), archive))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Report on the local mirror, and build an index the agent can actually use.

Reads clone_manifest.json + the live tree in D:\\OKTIMAS_REPOS and writes:

  INDEX.json   slug -> local path, domain, license, size, file count, entry hints
  REPORT.md    human summary: totals, per-domain table, failures, biggest repos

The index is the useful artefact: given a task, the agent can find which local
checkout covers it without touching the network.

Usage:
    python scripts/repo_mirror_report.py
    python scripts/repo_mirror_report.py --dest D:\\OKTIMAS_REPOS --json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECS = os.path.join(REPO_ROOT, "brain", "data", "empire_specs.json")
DEFAULT_DEST = r"D:\OKTIMAS_REPOS"
MANIFEST_NAME = "clone_manifest.json"

# files that tell an agent where to start reading a repo
ENTRY_HINTS = (
    "README.md", "README.rst", "readme.md", "README", "AGENTS.md",
    "package.json", "pyproject.toml", "setup.py", "requirements.txt",
    "Cargo.toml", "go.mod", "SKILL.md", "CLAUDE.md",
)


def human(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if abs(n) < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def scan_repo(path: str) -> dict:
    """Cheap facts about a checkout: size, file count, entry hints, languages."""
    out = {"bytes": 0, "files": 0, "entry": [], "dirs": 0}
    exts = defaultdict(int)
    try:
        for root, dirs, files in os.walk(path):
            if ".git" in dirs:
                dirs.remove(".git")
            out["dirs"] += len(dirs)
            for f in files:
                fp = os.path.join(root, f)
                try:
                    out["bytes"] += os.path.getsize(fp)
                except OSError:
                    continue
                out["files"] += 1
                ext = os.path.splitext(f)[1].lower()
                if ext:
                    exts[ext] += 1
                if root == path and f in ENTRY_HINTS:
                    out["entry"].append(f)
    except OSError:
        pass
    top = sorted(exts.items(), key=lambda kv: -kv[1])[:3]
    out["exts"] = [e for e, _ in top]
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=DEFAULT_DEST)
    ap.add_argument("--json", action="store_true", help="print the index to stdout")
    args = ap.parse_args(argv)

    if not os.path.isdir(args.dest):
        print(f"FAIL: mirror directory not found: {args.dest}")
        return 1

    rows = json.load(open(SPECS, encoding="utf-8"))
    specs = {}
    for r in rows:
        slug = str(r.get("slug") or "").strip()
        if "/" in slug:
            specs[slug] = r

    def dir_name(slug: str) -> str:
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))
        return safe[:120]

    index: dict[str, dict] = {}
    per_domain = defaultdict(lambda: {"count": 0, "bytes": 0})
    missing, present = [], []

    for slug, spec in specs.items():
        path = os.path.join(args.dest, dir_name(slug))
        if not os.path.isdir(os.path.join(path, ".git")):
            missing.append({"slug": slug, "domain": spec.get("domain"),
                            "license": spec.get("license")})
            continue
        info = scan_repo(path)
        entry = {"slug": slug,
                 "path": path,
                 "domain": spec.get("domain") or "general",
                 "license": spec.get("license") or "unverified",
                 **info}
        index[slug] = entry
        present.append(entry)
        d = per_domain[entry["domain"]]
        d["count"] += 1
        d["bytes"] += info["bytes"]

    total_bytes = sum(e["bytes"] for e in present)
    total_files = sum(e["files"] for e in present)

    # stray directories in the mirror that are not in the canon
    known = {dir_name(s) for s in specs}
    strays = [d for d in os.listdir(args.dest)
              if os.path.isdir(os.path.join(args.dest, d)) and d not in known
              and not d.startswith("_")]

    index_path = os.path.join(args.dest, "INDEX.json")
    payload = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dest": args.dest,
        "canon_total": len(specs),
        "cloned": len(present),
        "missing": len(missing),
        "total_bytes": total_bytes,
        "total_files": total_files,
        "repos": index,
        "not_cloned": sorted(missing, key=lambda m: m["slug"]),
    }
    with open(index_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, ensure_ascii=False)

    if args.json:
        print(json.dumps({"cloned": len(present), "missing": len(missing),
                          "bytes": total_bytes, "index": index_path}, indent=2))
        return 0

    biggest = sorted(present, key=lambda e: -e["bytes"])[:10]

    print(f"mirror        : {args.dest}")
    print(f"canon         : {len(specs)} repos")
    print(f"cloned        : {len(present)}  ({len(present) / max(1, len(specs)) * 100:.0f}%)")
    print(f"not cloned    : {len(missing)}")
    print(f"size on disk  : {human(total_bytes)} in {total_files:,} files")
    if strays:
        print(f"stray dirs    : {len(strays)} (not in canon)")
    print(f"index         : {index_path}")
    print()
    print("per domain:")
    for dom, d in sorted(per_domain.items(), key=lambda kv: -kv[1]["count"]):
        print(f"  {dom:<28} {d['count']:>4} repos   {human(d['bytes']):>10}")
    if biggest:
        print()
        print("largest checkouts:")
        for e in biggest:
            print(f"  {e['slug']:<52} {human(e['bytes']):>9}  {e['files']:>6} files")
    if missing:
        print()
        print("not cloned (first 15):")
        for m in sorted(missing, key=lambda m: m["slug"])[:15]:
            print(f"  {m['slug']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

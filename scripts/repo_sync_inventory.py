#!/usr/bin/env python3
"""OKTIMAS Repo Sync — on-disk inventory for D:\\OKTIMAS_REPOS.

Scans every cloned directory once, extracts its git origin URL, and writes a
dedupe-ready inventory so the sync manager never clones the same upstream twice.

Output: repo_sync/state/disk_inventory.json
    {
      "root": "D:\\OKTIMAS_REPOS",
      "generated": "...",
      "count": 1672,
      "by_slug": {"owner/repo": {"dir": "...", "url": "...", "bytes": 123}},
      "by_repo_name": {"repo": "owner/repo"}
    }

Usage:
    python scripts/repo_sync_inventory.py
    python scripts/repo_sync_inventory.py --root D:\\OKTIMAS_REPOS --no-size
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
OUT = WORKSPACE / "repo_sync" / "state" / "disk_inventory.json"

REMOTE_RE = re.compile(r'url\s*=\s*(\S+)')


def origin_url(git_dir: Path) -> str:
    cfg = git_dir / "config"
    try:
        text = cfg.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    m = REMOTE_RE.search(text)
    return m.group(1) if m else ""


def slug_from_url(url: str) -> str:
    u = url.strip()
    u = re.sub(r"\.git$", "", u)
    u = u.replace(":", "/")
    parts = [p for p in u.split("/") if p]
    if len(parts) >= 2:
        return f"{parts[-2]}/{parts[-1]}"
    return ""


def dir_size(path: Path, cap: int = 40_000) -> int:
    total = 0
    seen = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
            seen += 1
            if seen > cap * 20:
                return total
    return total


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", action="append", default=None,
                    help="sync root; repeat for several roots (default D:/F:)")
    ap.add_argument("--no-size", action="store_true")
    ap.add_argument("--merge", action="store_true",
                    help="merge into the existing inventory instead of replacing it")
    args = ap.parse_args(argv)

    roots = [Path(r) for r in (args.root or [r"D:\OKTIMAS_REPOS",
                                             r"C:\OKTIMAS_REPOS_TREELESS",
                                             r"F:\OKTIMAS_REPOS",
                                             r"F:\OKTIMAS_REPOS_948",
                                             r"F:\OKTIMAS_REPOS_W948",
                                             r"F:\OKTIMAS_EMPIRE",
                                             r"F:\OKTIMAS_META",
                                             r"F:\AGENT_REPOS"])]

    by_slug: dict[str, dict] = {}
    by_name: dict[str, str] = {}
    no_git: list[str] = []
    scanned: dict[str, int] = {}
    if args.merge and OUT.exists():
        try:
            prev = json.loads(OUT.read_text(encoding="utf-8"))
            by_slug.update(prev.get("by_slug") or {})
            by_name.update(prev.get("by_repo_name") or {})
            scanned.update(prev.get("roots") or {})
        except ValueError:
            pass
    for root in roots:
        if not root.is_dir():
            continue
        count = 0
        for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("_")):
            git = d / ".git"
            if not git.exists():
                no_git.append(f"{root.name}/{d.name}")
                continue
            url = origin_url(git)
            slug = slug_from_url(url) or d.name.replace("__", "/")
            entry = {"dir": d.name, "url": url, "slug": slug, "root": str(root)}
            if not args.no_size:
                entry["bytes"] = dir_size(d)
            by_slug.setdefault(slug.lower(), entry)
            by_name.setdefault(slug.split("/")[-1].lower(), slug.lower())
            count += 1
        scanned[str(root)] = count

    payload = {
        "roots": scanned,
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "count": len(by_slug),
        "without_git": no_git,
        "total_bytes": sum(int(v.get("bytes") or 0) for v in by_slug.values()),
        "by_slug": by_slug,
        "by_repo_name": by_name,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[inventory] roots={scanned}")
    print(f"[inventory] unique slugs={len(by_slug)}, "
          f"{payload['total_bytes'] / 1_000_000_000:.2f} GB, "
          f"dirs without .git={len(no_git)} -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

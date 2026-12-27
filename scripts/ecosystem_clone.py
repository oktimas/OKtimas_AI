"""OKTIMAS ecosystem clone — on-demand, verified, disk-safe repo clones.

Kyun on-demand: project drive (C:) par ~0.8 GB free hai; 1,189 repos ke clones
tens of GB maangte hain. Is liye source sirf tab clone hota hai jab zaroorat ho,
D: par, shallow + blob-filtered, aur record bhi hota hai.

Rules
    * Sirf manifest (brain/data/ecosystem_manifest_1189.json) ke GitHub URLs.
    * Koi arbitrary URL/path nahi — traversal aur injection reject.
    * Clone fail ho to partial directory hamesha delete hoti hai.
    * Overwrite nahi: existing target par refuse.
    * Har clone ka record: brain/data/ecosystem_clones.json

Usage
    python scripts/ecosystem_clone.py --num 3
    python scripts/ecosystem_clone.py --slug sckott/habanero
    python scripts/ecosystem_clone.py --num 3 --root D:\\OKTIMAS_REPOS
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

BASE = Path(__file__).resolve().parents[1]
MANIFEST = BASE / "brain" / "data" / "ecosystem_manifest_1189.json"
RECORD = BASE / "brain" / "data" / "ecosystem_clones.json"
DEFAULT_ROOT = Path(os.getenv("OKTIMAS_REPO_ROOT", r"D:\OKTIMAS_REPOS"))
SAFE_SLUG = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def load_manifest() -> Dict[int, Dict[str, Any]]:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {int(r["num"]): r for r in data["repos"]}


def resolve(num: Optional[int], slug: Optional[str]) -> Dict[str, Any]:
    repos = load_manifest()
    if num is not None:
        if num not in repos:
            raise SystemExit(f"num {num} manifest me nahi hai (1..1189)")
        return repos[num]
    if not slug or not SAFE_SLUG.match(slug):
        raise SystemExit("--slug owner/repo shape me do")
    for row in repos.values():
        if row["slug"].casefold() == slug.casefold():
            return row
    raise SystemExit(f"slug {slug} manifest me nahi hai — pehle list me add karo")


def target_dir(root: Path, row: Dict[str, Any]) -> Path:
    owner, repo = row["slug"].split("/", 1)
    safe = f"{owner}__{repo}".replace("/", "_")
    path = (root / safe).resolve()
    if root.resolve() not in path.parents:
        raise SystemExit("target escapes root — refused")
    return path


def load_records() -> Dict[str, Any]:
    try:
        return json.loads(RECORD.read_text(encoding="utf-8"))
    except Exception:
        return {"clones": {}}


def save_records(records: Dict[str, Any]) -> None:
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    tmp = RECORD.with_suffix(".tmp")
    tmp.write_text(json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, RECORD)


def commit_of(path: Path) -> str:
    try:
        out = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                             capture_output=True, text=True, timeout=30)
        return out.stdout.strip() if out.returncode == 0 else ""
    except Exception:
        return ""


def tree_size(path: Path) -> int:
    total = 0
    for item in path.rglob("*"):
        try:
            if item.is_file():
                total += item.stat().st_size
        except OSError:
            continue
    return total


def clone(row: Dict[str, Any], root: Path, timeout: int = 900) -> Dict[str, Any]:
    dest = target_dir(root, row)
    if dest.exists():
        return {"ok": False, "error": "target already exists; refusing to overwrite",
                "path": str(dest), "num": row["num"]}
    if shutil.which("git") is None:
        return {"ok": False, "error": "git not found", "num": row["num"]}
    root.mkdir(parents=True, exist_ok=True)
    cmd = ["git", "clone", "--depth", "1", "--single-branch",
           "--filter=blob:none", row["url"] + ".git", str(dest)]
    started = time.time()
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, shell=False)
    except subprocess.TimeoutExpired:
        shutil.rmtree(dest, ignore_errors=True)
        return {"ok": False, "error": f"clone timed out after {timeout}s", "num": row["num"]}
    if out.returncode != 0:
        shutil.rmtree(dest, ignore_errors=True)
        detail = (out.stderr or out.stdout or "").strip()[-1200:]
        return {"ok": False, "error": f"git clone failed ({out.returncode}): {detail}",
                "num": row["num"], "url": row["url"]}
    entry = {
        "num": row["num"], "slug": row["slug"], "url": row["url"],
        "path": str(dest), "commit": commit_of(dest),
        "bytes": tree_size(dest), "cloned_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "seconds": round(time.time() - started, 2),
        "license_file": next((n for n in ("LICENSE", "LICENSE.txt", "LICENSE.md", "COPYING")
                              if (dest / n).is_file()), ""),
    }
    records = load_records()
    records.setdefault("clones", {})[row["slug"].casefold()] = entry
    save_records(records)
    return {"ok": True, **entry}


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser(description="On-demand manifest-verified repo clone")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--num", type=int)
    g.add_argument("--slug")
    ap.add_argument("--root", default=str(DEFAULT_ROOT))
    ap.add_argument("--timeout", type=int, default=900)
    args = ap.parse_args(argv)

    row = resolve(args.num, args.slug)
    result = clone(row, Path(args.root), timeout=args.timeout)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())

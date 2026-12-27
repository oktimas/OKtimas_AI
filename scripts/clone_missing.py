"""Clone every missing requested repo into OKTIMAS (resume-safe, budgeted).

Source of truth: brain/data/repo_verification.json (missing list) — produced by
scripts/verify_repos.py. Har clone ke baad record + license detection update.

Rules
    * Shallow + blob-filtered clones into D:\\OKTIMAS_REPOS\\<owner>__<repo>.
    * Resume-safe: already cloned dirs are skipped; record file is updated per repo.
    * Disk budget: stop before free space drops under --min-free-gb (default 1.5).
    * License detection LOCAL: LICENSE*/COPYING* file se SPDX guess (no API rate limits).
    * Failures are recorded honestly (no retry loop, no fake success).

Usage
    python scripts/clone_missing.py --limit 50
    python scripts/clone_missing.py --limit 500 --min-free-gb 2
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
from typing import Any, Dict, List, Optional

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "brain" / "data"
VERIFY = DATA / "repo_verification.json"
RECORD = DATA / "ecosystem_clones.json"
CLONE_ROOT = Path(os.getenv("OKTIMAS_REPO_ROOT", r"D:\OKTIMAS_REPOS"))
SAFE_SLUG = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")

LICENSE_PATTERNS = [
    ("Apache-2.0", re.compile(r"apache license|apache-2\.0|version 2\.0", re.I)),
    ("GPL-3.0", re.compile(r"gnu general public license.*version 3|gpl-3", re.I | re.S)),
    ("GPL-2.0", re.compile(r"gnu general public license.*version 2|gpl-2", re.I | re.S)),
    ("LGPL", re.compile(r"lesser general public license", re.I)),
    ("AGPL", re.compile(r"affero general public license", re.I)),
    ("MPL-2.0", re.compile(r"mozilla public license", re.I)),
    ("EUPL-1.1", re.compile(r"european union public licen[cs]e|eupl", re.I)),
    ("BSD-3-Clause", re.compile(r"redistribution and use in source and binary forms", re.I)),
    ("MIT", re.compile(r"permission is hereby granted, free of charge", re.I)),
    ("ISC", re.compile(r"permission to use, copy, modify, and(/or)? distribute", re.I)),
    ("Unlicense", re.compile(r"this is free and unencumbered software", re.I)),
    ("CC0-1.0", re.compile(r"cc0 1\.0|creative commons zero", re.I)),
    ("Blue Oak", re.compile(r"blue oak model license", re.I)),
]


def free_gb(path: Path) -> float:
    try:
        usage = shutil.disk_usage(path)
        return usage.free / (1024 ** 3)
    except Exception:
        return 0.0


def clone_name(slug: str) -> str:
    return slug.replace("/", "__", 1)


GIT_TMP = Path(os.getenv("OKTIMAS_GIT_TMP", r"D:\OKTIMAS_REPOS\.git_tmp"))
LICENSE_CANDIDATES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "COPYING",
                      "COPYING.md", "LICENSE.rst", "LICENSE-MIT", "LICENSE-APACHE")


def _license_from_text(text: str) -> str:
    if re.search(r"gnu general public license", text, re.I):
        if re.search(r"version 3", text, re.I):
            return "GPL-3.0"
        if re.search(r"version 2", text, re.I):
            return "GPL-2.0"
    for label, pattern in LICENSE_PATTERNS:
        if pattern.search(text):
            return label
    return ""


def detect_license(path: Path) -> str:
    """Guess SPDX from checked-out license files (offline)."""
    for name in LICENSE_CANDIDATES:
        candidate = path / name
        if not candidate.is_file():
            continue
        try:
            text = candidate.read_text(encoding="utf-8", errors="ignore")[:20000]
        except OSError:
            continue
        label = _license_from_text(text)
        if label:
            return label
    if (path / "LICENSE-MIT").exists() and (path / "LICENSE-APACHE").exists():
        return "MIT OR Apache-2.0"
    return "unknown"


def detect_license_git(path: Path) -> str:
    """Read only the LICENSE blob from a no-checkout clone (tiny fetch)."""
    env = {**os.environ, "TMP": str(GIT_TMP), "TEMP": str(GIT_TMP), "TMPDIR": str(GIT_TMP)}
    for name in LICENSE_CANDIDATES:
        try:
            proc = subprocess.run(["git", "-C", str(path), "show", f"HEAD:{name}"],
                                  capture_output=True, text=True, timeout=60, env=env)
        except Exception:
            continue
        if proc.returncode == 0 and proc.stdout:
            label = _license_from_text(proc.stdout[:20000])
            if label:
                return label
    return "unknown"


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


def clone_one(slug: str, timeout: int = 600, checkout: bool = False) -> Dict[str, Any]:
    if not SAFE_SLUG.match(slug):
        return {"ok": False, "slug": slug, "error": "unsafe slug"}
    dest = (CLONE_ROOT / clone_name(slug)).resolve()
    if CLONE_ROOT.resolve() not in dest.parents:
        return {"ok": False, "slug": slug, "error": "path escapes clone root"}
    if dest.exists():
        return {"ok": True, "slug": slug, "skipped": True, "path": str(dest)}
    CLONE_ROOT.mkdir(parents=True, exist_ok=True)
    GIT_TMP.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "TMP": str(GIT_TMP), "TEMP": str(GIT_TMP), "TMPDIR": str(GIT_TMP)}
    started = time.time()
    cmd = ["git", "clone", "--depth", "1", "--single-branch", "--filter=blob:none"]
    if not checkout:
        cmd.append("--no-checkout")
    cmd += [f"https://github.com/{slug}.git", str(dest)]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                              env=env)
    except subprocess.TimeoutExpired:
        shutil.rmtree(dest, ignore_errors=True)
        return {"ok": False, "slug": slug, "error": f"timeout {timeout}s"}
    if proc.returncode != 0:
        shutil.rmtree(dest, ignore_errors=True)
        return {"ok": False, "slug": slug,
                "error": (proc.stderr or proc.stdout or "").strip()[-300:]}
    size = tree_size(dest)
    if size > 500 * 1024 * 1024:  # safety: never let one repo eat the budget
        shutil.rmtree(dest, ignore_errors=True)
        return {"ok": False, "slug": slug,
                "error": f"clone too large ({size // (1024*1024)} MB) — removed"}
    license_detected = detect_license(dest) if checkout else detect_license_git(dest)
    return {
        "ok": True, "slug": slug, "path": str(dest), "checkout": checkout,
        "commit": commit_of(dest), "bytes": size,
        "license_detected": license_detected,
        "cloned_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "seconds": round(time.time() - started, 1),
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Clone missing requested repos")
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--min-free-gb", type=float, default=1.0)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--checkout", action="store_true",
                    help="full working tree (default: metadata-only, no checkout)")
    args = ap.parse_args(argv)

    if not VERIFY.is_file():
        print("repo_verification.json missing — run scripts/verify_repos.py first", file=sys.stderr)
        return 2
    data = json.loads(VERIFY.read_text(encoding="utf-8"))
    missing = [r["slug"] for r in data.get("missing", []) if r.get("slug")]
    records = load_records()
    done = 0
    results = []
    for slug in missing:
        if done >= max(1, args.limit):
            break
        if free_gb(CLONE_ROOT if CLONE_ROOT.exists() else Path("D:/")) < args.min_free_gb:
            results.append({"ok": False, "slug": slug, "error": "disk budget reached"})
            break
        result = clone_one(slug, timeout=args.timeout, checkout=args.checkout)
        results.append(result)
        if result.get("ok"):
            done += 1
            records.setdefault("clones", {})[slug.casefold()] = {
                "slug": slug, "path": result.get("path"),
                "checkout": bool(result.get("checkout")),
                "commit": result.get("commit", ""), "bytes": result.get("bytes", 0),
                "license_detected": result.get("license_detected", "unknown"),
                "cloned_at": result.get("cloned_at", ""),
            }
            save_records(records)
    summary = {
        "attempted": len(results),
        "cloned": sum(1 for r in results if r.get("ok") and not r.get("skipped")),
        "failed": sum(1 for r in results if not r.get("ok")),
        "free_gb": round(free_gb(CLONE_ROOT if CLONE_ROOT.exists() else Path("D:/")), 2),
        "remaining_missing": max(0, len(missing) - done),
    }
    print(json.dumps({"summary": summary, "last": results[-5:]}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

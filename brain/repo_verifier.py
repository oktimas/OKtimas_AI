"""Repo verifier — cloned? integrated? missing? (OSS programme truth tools).

Reads `brain/data/repo_verification.json` (produced by scripts/verify_repos.py)
and exposes the truth to the agent:

    status()                 counts: total / cloned / integrated / missing / gated
    missing(limit)           the actual missing list (not cloned, not integrated)
    check(query)             one repo by number or slug
    refresh(approved)        re-run the verifier (writes JSON + MD)
    clone_missing(limit)     clone the next missing repos (approval-gated)

Safety
    * Read-only by default.
    * `refresh` / `clone_missing` run as subprocesses and need approved=True.
    * Clone runs are budgeted by the script itself (disk-aware).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "brain" / "data"
VERIFY = DATA / "repo_verification.json"
SCRIPT_VERIFY = BASE / "scripts" / "verify_repos.py"
SCRIPT_CLONE = BASE / "scripts" / "clone_missing.py"


def _load() -> Dict[str, Any]:
    try:
        return json.loads(VERIFY.read_text(encoding="utf-8"))
    except Exception:
        return {"summary": {}, "missing": [], "repos": []}


def status() -> Dict[str, Any]:
    data = _load()
    summary = dict(data.get("summary", {}))
    if not summary:
        return {"ok": False, "error": "verification missing — run refresh(approved=True)"}
    return {"ok": True, **summary}


def missing(limit: int = 50) -> Dict[str, Any]:
    data = _load()
    rows = data.get("missing", [])
    if not rows:
        return {"ok": False, "error": "no verification data — run refresh(approved=True)"}
    cap = max(1, min(int(limit or 50), 500))
    return {"ok": True, "missing_count": len(rows), "returned": min(cap, len(rows)),
            "repos": rows[:cap]}


def check(query: Any) -> Dict[str, Any]:
    data = _load()
    repos = data.get("repos", [])
    if not repos:
        return {"ok": False, "error": "no verification data — run refresh(approved=True)"}
    text = str(query or "").strip().casefold()
    if not text:
        return {"ok": False, "error": "query is required"}
    for row in repos:
        if str(row.get("num")) == text or str(row.get("slug", "")).casefold() == text:
            return {"ok": True, **row}
    for row in repos:
        if text in str(row.get("slug", "")).casefold() or text in str(row.get("name", "")).casefold():
            return {"ok": True, **row}
    return {"ok": False, "error": f"not found in verification: {query}"}


def _run(script: Path, args: List[str], timeout: int) -> Dict[str, Any]:
    try:
        proc = subprocess.run([sys.executable, str(script), *args],
                              capture_output=True, text=True, timeout=timeout, cwd=str(BASE))
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"timed out after {timeout}s"}
    detail = (proc.stdout or "").strip()[-2000:]
    if proc.returncode != 0:
        return {"ok": False, "error": (proc.stderr or detail or "failed")[-1000:]}
    return {"ok": True, "output": detail}


def refresh(approved: bool = False, timeout: int = 900) -> Dict[str, Any]:
    """Re-run scripts/verify_repos.py (approval-gated; writes JSON + MD)."""
    if approved is not True:
        return {"ok": False, "error": "approval required: pass approved=True"}
    return _run(SCRIPT_VERIFY, [], timeout)


def clone_missing(limit: int = 10, approved: bool = False, timeout: int = 3600) -> Dict[str, Any]:
    """Clone the next missing repos (approval-gated; disk-budgeted by the script)."""
    if approved is not True:
        return {"ok": False, "error": "approval required: pass approved=True"}
    cap = max(1, min(int(limit or 10), 500))
    return _run(SCRIPT_CLONE, ["--limit", str(cap)], timeout)


def info() -> Dict[str, Any]:
    return {
        "name": "repo_verifier",
        "verification_file": str(VERIFY),
        "verify_script": str(SCRIPT_VERIFY),
        "clone_script": str(SCRIPT_CLONE),
        "native_tools": ["repos_status", "repos_missing", "repos_check",
                         "repos_refresh", "repos_clone_missing"],
        "approval_required_for": ["repos_refresh", "repos_clone_missing"],
    }


__all__ = ["status", "missing", "check", "refresh", "clone_missing", "info"]

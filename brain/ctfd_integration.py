"""CTFd — capture-the-flag platform API contract (repo #461).

Upstream: https://github.com/CTFd/CTFd (Apache-2.0, verified via GitHub API
2026-12-10). Independent implementation of CTFd's public REST contract;
no upstream code is copied.

Ops (offline, deterministic)
    api_url(base, path, params)     /api/v1 URL builder
    normalize_challenge(ch)         challenge JSON -> compact record
    standings(solves)               offline scoreboard from solve records
    info()

Safety
    * Fully offline; no server/token needed here.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List
from urllib.parse import urlencode

REPO = "https://github.com/CTFd/CTFd"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-10)"


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def api_url(base: str, path: str = "/api/v1/challenges",
            params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Build a CTFd API URL (offline)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith(("http://", "https://")):
        return {"ok": False, "error": "base must be http(s)"}
    route = _text(path, 300)
    if not route.startswith("/api/v1/"):
        return {"ok": False, "error": "path must start with /api/v1/"}
    query = {str(k): _text(v, 200) for k, v in (params or {}).items() if v is not None}
    url = root + route + (("?" + urlencode(query)) if query else "")
    return {"ok": True, "url": url, "path": route, "params": sorted(query)}


def normalize_challenge(challenge: Any) -> Dict[str, Any]:
    """Normalize a CTFd challenge object (offline)."""
    if not isinstance(challenge, dict):
        raise ValueError("challenge must be a mapping")
    return {
        "id": challenge.get("id"),
        "name": _text(challenge.get("name"), 300),
        "category": _text(challenge.get("category"), 120),
        "value": int(challenge.get("value") or 0),
        "type": _text(challenge.get("type"), 60) or "standard",
        "state": _text(challenge.get("state"), 40),
        "solves": int(challenge.get("solves") or 0),
        "description_chars": len(_text(challenge.get("description"), 20000)),
    }


def standings(solves: Any) -> Dict[str, Any]:
    """Compute an offline scoreboard from solve records.

    Each solve: {"user": "name", "value": 100, "date": "2024-01-01T10:00:00Z"}.
    Ranking: total points desc, then earliest last-solve asc.
    """
    if not isinstance(solves, (list, tuple)):
        return {"ok": False, "error": "solves must be a list"}
    totals: Dict[str, int] = {}
    last: Dict[str, str] = {}
    for solve in solves:
        if not isinstance(solve, dict):
            continue
        user = _text(solve.get("user") or solve.get("team"), 200)
        if not user:
            continue
        try:
            value = int(solve.get("value") or 0)
        except Exception:
            value = 0
        totals[user] = totals.get(user, 0) + max(0, value)
        when = _text(solve.get("date"), 40)
        if when and (user not in last or when < last[user]):
            last[user] = when
    rows = [{"user": u, "score": s, "last_solve": last.get(u, "")}
            for u, s in totals.items()]
    rows.sort(key=lambda r: (-r["score"], r["last_solve"] or "9999", r["user"]))
    for index, row in enumerate(rows, 1):
        row["rank"] = index
    return {"ok": True, "players": len(rows), "standings": rows}


def info() -> Dict[str, Any]:
    return {
        "number": 461,
        "name": "CTFd",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["api_url", "normalize_challenge", "standings", "info"],
        "native_tools": ["ctfd_url", "ctfd_challenge", "ctfd_standings", "ctfd_info"],
        "note": "independent API-contract implementation; Apache-2.0 code not copied",
    }


def tool_url(base: str, path: str = "/api/v1/challenges",
             params: Any = None) -> Dict[str, Any]:
    if params is not None and not isinstance(params, dict):
        return {"ok": False, "error": "params must be a mapping"}
    return api_url(base, path, params)


def tool_challenge(challenge: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "challenge": normalize_challenge(challenge)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_standings(solves: Any) -> Dict[str, Any]:
    return standings(solves)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "api_url", "normalize_challenge", "standings",
           "info", "tool_url", "tool_challenge", "tool_standings", "tool_info"]

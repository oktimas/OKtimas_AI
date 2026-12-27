"""pybaseball — baseball stats, native OKTIMAS integration (repo #52).

Upstream: https://github.com/jldbc/pybaseball (MIT, verified 2026-12-07).
Source is NOT vendored; installed package ``pybaseball==2.2.7`` is wrapped in
offline-first OKTIMAS ops.

Ops (offline maths)
    batting_line(stats)      AVG / OBP / SLG / OPS from counting stats
    normalize_rows(rows)     JSON-safe records from caller data

Ops (network opt-in)
    statcast(start, end)     Statcast pitch-level data
    season_batting(season)   FanGraphs/Baseball-Reference batting table

Safety
    * Network opt-in per call (``allow_network=True``).
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Callable, Dict, List, Optional

REPO = "https://github.com/jldbc/pybaseball"
PACKAGE = "pybaseball"
PINNED_VERSION = "2.2.7"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-07)"
MAX_ROWS = 500
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

try:  # optional dependency
    import pybaseball  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("pybaseball")
    except Exception:
        INSTALLED_VERSION = "unknown"
except BaseException as exc:  # pragma: no cover
    pybaseball = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _int(stats: Dict[str, Any], *names: str) -> int:
    for name in names:
        if name in stats:
            value = stats[name]
            try:
                return max(0, int(float(value)))
            except Exception:
                return 0
    return 0


def batting_line(stats: Any) -> Dict[str, Any]:
    """Compute AVG/OBP/SLG/OPS from counting stats (offline, deterministic)."""
    if not isinstance(stats, dict):
        return {"ok": False, "error": "stats must be a mapping"}
    ab = _int(stats, "AB", "at_bats", "atBats")
    hits = _int(stats, "H", "hits")
    doubles = _int(stats, "2B", "doubles")
    triples = _int(stats, "3B", "triples")
    homers = _int(stats, "HR", "home_runs", "homeRuns")
    walks = _int(stats, "BB", "walks")
    hbp = _int(stats, "HBP", "hit_by_pitch", "hitByPitch")
    sac_flies = _int(stats, "SF", "sac_flies", "sacFlies")
    if ab <= 0:
        return {"ok": False, "error": "AB (at bats) must be positive"}
    if hits > ab:
        return {"ok": False, "error": "H cannot exceed AB"}
    singles = max(0, hits - doubles - triples - homers)
    total_bases = singles + 2 * doubles + 3 * triples + 4 * homers
    avg = hits / ab
    obp_den = ab + walks + hbp + sac_flies
    obp = (hits + walks + hbp) / obp_den if obp_den > 0 else 0.0
    slg = total_bases / ab
    return {
        "ok": True,
        "avg": round(avg, 3),
        "obp": round(obp, 3),
        "slg": round(slg, 3),
        "ops": round(obp + slg, 3),
        "total_bases": total_bases,
        "plate_appearances": obp_den,
    }


def normalize_rows(rows: Any, limit: int = MAX_ROWS) -> Dict[str, Any]:
    """Trim DataFrame-like or dict rows into JSON-safe records (offline)."""
    if rows is None:
        return {"ok": False, "error": "rows are required"}
    if hasattr(rows, "to_dict"):
        try:
            rows = rows.to_dict(orient="records")
        except Exception:
            try:
                rows = rows.to_dict()
            except Exception as exc:
                return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    if isinstance(rows, dict):
        rows = [rows]
    if not isinstance(rows, (list, tuple)):
        return {"ok": False, "error": "rows must be a list, dict or DataFrame"}
    cleaned: List[Dict[str, Any]] = []
    for row in rows[: max(1, min(int(limit or MAX_ROWS), MAX_ROWS))]:
        if not isinstance(row, dict):
            continue
        cleaned.append({_text(k, 80): (v if isinstance(v, (int, float, bool)) or v is None
                                       else _text(v, 400))
                        for k, v in row.items()})
    return {"ok": True, "count": len(cleaned), "rows": cleaned}


def statcast(start_dt: str, end_dt: str, *, allow_network: bool = False,
             fetcher: Optional[Callable[..., Any]] = None) -> Dict[str, Any]:
    """Pitch-level Statcast data for a date range (network opt-in)."""
    start, end = _text(start_dt, 10), _text(end_dt, 10)
    if not DATE_RE.match(start) or not DATE_RE.match(end):
        return {"ok": False, "error": "dates must look like 2024-04-01"}
    if start > end:
        return {"ok": False, "error": "start date must not be after end date"}
    if not allow_network:
        return {"ok": False, "error": "network disabled: pass allow_network=True (user-approved) to call Baseball Savant"}
    try:
        fn = fetcher or pybaseball.statcast
        data = fn(start, end)
        return {"ok": True, "start": start, "end": end, **normalize_rows(data)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def season_batting(season: int, *, allow_network: bool = False,
                   fetcher: Optional[Callable[..., Any]] = None) -> Dict[str, Any]:
    """Season batting table (network opt-in)."""
    try:
        year = int(season)
    except Exception:
        return {"ok": False, "error": "season must be a year like 2024"}
    if not 1871 <= year <= 2100:
        return {"ok": False, "error": "season out of range"}
    if not allow_network:
        return {"ok": False, "error": "network disabled: pass allow_network=True (user-approved)"}
    try:
        fn = fetcher or pybaseball.batting_stats
        data = fn(year)
        return {"ok": True, "season": year, **normalize_rows(data)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 52,
        "name": "pybaseball",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "opt-in per call via allow_network=True",
        "ops": ["batting_line", "normalize_rows", "statcast", "season_batting", "info"],
        "native_tools": ["baseball_line", "baseball_statcast", "baseball_batting", "baseball_info"],
        "limits": {"max_rows": MAX_ROWS},
    }


def tool_line(stats: Any) -> Dict[str, Any]:
    return batting_line(stats)


def tool_statcast(start_dt: str, end_dt: str, allow_network: bool = False) -> Dict[str, Any]:
    return statcast(start_dt, end_dt, allow_network=allow_network)


def tool_batting(season: Any, allow_network: bool = False) -> Dict[str, Any]:
    return season_batting(season, allow_network=allow_network)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "batting_line", "normalize_rows", "statcast",
           "season_batting", "info", "tool_line", "tool_statcast",
           "tool_batting", "tool_info"]

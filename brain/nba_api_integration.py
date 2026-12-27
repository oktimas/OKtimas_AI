"""nba_api — NBA stats, native OKTIMAS integration (repo #51).

Upstream: https://github.com/swar/nba_api (MIT, verified via GitHub API
2026-12-07). Source is NOT vendored; installed package ``nba_api==1.12.0`` is
wrapped in offline-first OKTIMAS ops.

Ops
    normalize_season(season)                 "2023-24" validation (offline)
    parse_rows(rows)                         tidy records from endpoint data (offline)
    team_stats(season)                       live LeagueDashTeamStats (opt-in)
    scoreboard(game_date)                    live ScoreboardV2 (opt-in)
    info()

Safety
    * Network opt-in per call (``allow_network=True``).
    * Endpoint responses are trimmed and never cached to disk here.
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Callable, Dict, Iterable, List, Optional

REPO = "https://github.com/swar/nba_api"
PACKAGE = "nba_api"
PINNED_VERSION = "1.12.0"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-07)"
MAX_ROWS = 500
SEASON_RE = re.compile(r"^\d{4}-\d{2}$")

try:  # optional dependency
    import nba_api  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("nba_api")
    except Exception:
        INSTALLED_VERSION = "unknown"
except BaseException as exc:  # pragma: no cover
    nba_api = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def normalize_season(season: Any) -> Dict[str, Any]:
    """Validate an NBA season string like ``2023-24`` (offline)."""
    text = _text(season, 20)
    if not SEASON_RE.match(text):
        return {"ok": False, "error": "season must look like 2023-24", "season": text}
    start, end = text.split("-")
    if int(end) != (int(start) + 1) % 100:
        return {"ok": False, "error": "season end year must follow the start year",
                "season": text}
    return {"ok": True, "season": text}


def parse_rows(rows: Any, limit: int = MAX_ROWS) -> Dict[str, Any]:
    """Trim endpoint row dicts into JSON-safe records (offline)."""
    if rows is None:
        return {"ok": False, "error": "rows are required"}
    if isinstance(rows, dict):
        # normalized-dict payload: take the first list of dicts
        candidate: Any = None
        for value in rows.values():
            if isinstance(value, list) and (not value or isinstance(value[0], dict)):
                candidate = value
                break
        rows = candidate if candidate is not None else [rows]
    if not isinstance(rows, (list, tuple)):
        return {"ok": False, "error": "rows must be a list or dict"}
    clean: List[Dict[str, Any]] = []
    for row in rows[: max(1, min(int(limit or MAX_ROWS), MAX_ROWS))]:
        if not isinstance(row, dict):
            continue
        clean.append({_text(k, 80): (v if isinstance(v, (int, float, bool)) or v is None
                                     else _text(v, 400))
                      for k, v in row.items()})
    return {"ok": True, "count": len(clean), "rows": clean}


def _extract(payload: Any) -> Any:
    if isinstance(payload, dict):
        return payload
    for method in ("get_normalized_dict", "get_dict"):
        fn = getattr(payload, method, None)
        if callable(fn):
            try:
                return fn()
            except Exception:
                continue
    for attr in ("normalized_dict", "result_sets"):
        value = getattr(payload, attr, None)
        if value is not None:
            return value
    raise ValueError("endpoint returned an unsupported payload")


def team_stats(season: str, *, allow_network: bool = False,
               endpoint: Optional[Callable[..., Any]] = None) -> Dict[str, Any]:
    """League-wide team stats per game for a season (network opt-in)."""
    check = normalize_season(season)
    if not check["ok"]:
        return check
    if not allow_network:
        return {"ok": False, "season": check["season"],
                "error": "network disabled: pass allow_network=True (user-approved) to call NBA.com"}
    try:
        if endpoint is None:
            from nba_api.stats.endpoints import leaguedashteamstats  # type: ignore

            endpoint = leaguedashteamstats.LeagueDashTeamStats
        payload = endpoint(season=check["season"], per_mode_detailed="PerGame")
        return {"ok": True, "season": check["season"], **parse_rows(_extract(payload))}
    except Exception as exc:
        return {"ok": False, "season": check["season"], "error": f"{type(exc).__name__}: {exc}"}


def scoreboard(game_date: str, *, allow_network: bool = False,
               endpoint: Optional[Callable[..., Any]] = None) -> Dict[str, Any]:
    """Games for a given date (network opt-in)."""
    text = _text(game_date, 20)
    if not re.match(r"^\d{2}/\d{2}/\d{4}$", text):
        return {"ok": False, "error": "game_date must look like 01/15/2024"}
    if not allow_network:
        return {"ok": False, "date": text,
                "error": "network disabled: pass allow_network=True (user-approved) to call NBA.com"}
    try:
        if endpoint is None:
            from nba_api.stats.endpoints import scoreboardv2  # type: ignore

            endpoint = scoreboardv2.ScoreboardV2
        payload = endpoint(game_date=text)
        return {"ok": True, "date": text, **parse_rows(_extract(payload))}
    except Exception as exc:
        return {"ok": False, "date": text, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 51,
        "name": "nba_api",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "opt-in per call via allow_network=True (NBA.com endpoints)",
        "ops": ["normalize_season", "parse_rows", "team_stats", "scoreboard", "info"],
        "native_tools": ["nba_team_stats", "nba_scoreboard", "nba_season", "nba_info"],
        "limits": {"max_rows": MAX_ROWS},
    }


def tool_team_stats(season: str, allow_network: bool = False) -> Dict[str, Any]:
    return team_stats(season, allow_network=allow_network)


def tool_scoreboard(game_date: str, allow_network: bool = False) -> Dict[str, Any]:
    return scoreboard(game_date, allow_network=allow_network)


def tool_season(season: Any) -> Dict[str, Any]:
    return normalize_season(season)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "normalize_season", "parse_rows", "team_stats",
           "scoreboard", "info", "tool_team_stats", "tool_scoreboard",
           "tool_season", "tool_info"]

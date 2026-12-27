"""FastF1 — Formula 1 timing/telemetry, native OKTIMAS integration (repo #55).

Upstream: https://github.com/theOehrly/Fast-F1 (MIT, verified 2026-12-07).
Source is NOT vendored; installed package ``fastf1==3.10.0`` is wrapped.

Ops (offline maths)
    format_laptime(seconds)     83.456 -> "1:23.456"
    parse_laptime(text)         "1:23.456" -> 83.456
    session_summary(session)    compact summary of a loaded session

Ops (network opt-in)
    load_session(year, gp, identifier)   fetch + load a session (no telemetry)

Safety
    * Network opt-in per call (``allow_network=True``).
    * Loader disables telemetry/weather by default (small, fast, honest).
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, Optional

REPO = "https://github.com/theOehrly/Fast-F1"
PACKAGE = "fastf1"
PINNED_VERSION = "3.10.0"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-07)"
SESSION_IDS = ("FP1", "FP2", "FP3", "Q", "SQ", "S", "R")

try:  # optional dependency
    import fastf1  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("fastf1")
    except Exception:
        INSTALLED_VERSION = getattr(fastf1, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    fastf1 = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 200) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def format_laptime(seconds: Any) -> Dict[str, Any]:
    """Format lap seconds as M:SS.mmm (offline)."""
    try:
        value = float(seconds)
    except Exception:
        return {"ok": False, "error": "seconds must be a number"}
    if value < 0 or value > 3600:
        return {"ok": False, "error": "seconds out of range (0..3600)"}
    minutes = int(value // 60)
    rest = value - minutes * 60
    text = f"{minutes}:{rest:06.3f}" if minutes else f"{rest:.3f}"
    return {"ok": True, "seconds": round(value, 3), "lap_time": text}


def parse_laptime(text: Any) -> Dict[str, Any]:
    """Parse ``M:SS.mmm`` or ``SS.mmm`` into seconds (offline)."""
    raw = _text(text, 30)
    if not raw:
        return {"ok": False, "error": "text is required"}
    if ":" in raw:
        parts = raw.split(":")
        if len(parts) != 2 or not parts[0].isdigit():
            return {"ok": False, "error": "expected M:SS.mmm"}
        try:
            seconds = int(parts[0]) * 60 + float(parts[1])
        except Exception:
            return {"ok": False, "error": "invalid lap time"}
    else:
        try:
            seconds = float(raw)
        except Exception:
            return {"ok": False, "error": "invalid lap time"}
    return {"ok": True, "seconds": round(seconds, 3), "lap_time": raw}


def session_summary(session: Any) -> Dict[str, Any]:
    """Compact summary of a FastF1 session object (offline)."""
    if session is None:
        return {"ok": False, "error": "session is required"}
    try:
        event = getattr(session, "event", None)
        laps = getattr(session, "laps", None)
        drivers = getattr(session, "drivers", None)
        return {
            "ok": True,
            "event": _text(getattr(event, "EventName", "") or getattr(event, "name", ""), 120),
            "session": _text(getattr(session, "name", ""), 40),
            "year": getattr(event, "year", None),
            "drivers": len(drivers) if hasattr(drivers, "__len__") else None,
            "laps": len(laps) if hasattr(laps, "__len__") else None,
        }
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def load_session(year: Any, gp: Any, identifier: str = "R", *,
                 allow_network: bool = False, loader: Any = None) -> Dict[str, Any]:
    """Fetch and load a FastF1 session without telemetry (network opt-in)."""
    try:
        season = int(year)
    except Exception:
        return {"ok": False, "error": "year must be an integer"}
    if not 1950 <= season <= 2100:
        return {"ok": False, "error": "year out of range"}
    ident = _text(identifier, 10).upper() or "R"
    if ident not in SESSION_IDS:
        return {"ok": False, "error": f"identifier must be one of {SESSION_IDS}"}
    place = _text(gp, 120)
    if not place:
        return {"ok": False, "error": "gp is required"}
    if not allow_network:
        return {"ok": False, "error": "network disabled: pass allow_network=True (user-approved) to download F1 data"}
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"fastf1 not installed ({LOAD_ERROR})"}
    try:
        get_session = loader or fastf1.get_session
        session = get_session(season, place, ident)
        if hasattr(session, "load"):
            session.load(telemetry=False, weather=False, messages=False)
        return {"ok": True, "year": season, "gp": place, "identifier": ident,
                **session_summary(session)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 55,
        "name": "FastF1",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "session loads: allow_network=True; telemetry off by default",
        "session_ids": list(SESSION_IDS),
        "ops": ["format_laptime", "parse_laptime", "session_summary", "load_session", "info"],
        "native_tools": ["f1_laptime", "f1_parse_laptime", "f1_session", "f1_info"],
    }


def tool_laptime(seconds: Any) -> Dict[str, Any]:
    return format_laptime(seconds)


def tool_parse_laptime(text: Any) -> Dict[str, Any]:
    return parse_laptime(text)


def tool_session(year: Any, gp: Any, identifier: str = "R",
                 allow_network: bool = False) -> Dict[str, Any]:
    return load_session(year, gp, identifier, allow_network=allow_network)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "SESSION_IDS", "format_laptime", "parse_laptime",
           "session_summary", "load_session", "info", "tool_laptime",
           "tool_parse_laptime", "tool_session", "tool_info"]

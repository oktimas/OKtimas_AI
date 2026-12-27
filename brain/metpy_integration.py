"""MetPy — meteorological calculations (600-list #343).

Upstream: https://github.com/Unidata/MetPy (BSD-3-Clause, verified via GitHub API
2026-12-18). Installed package ``metpy==1.7.1`` is wrapped in OKTIMAS-native
offline ops; no source vendored.

Ops (offline, real atmospheric science)
    dewpoint(t_c, rh_pct)            Magnus/Clausius dewpoint in °C
    wind_chill(t_c, wind_kmh)        wind chill in °C (valid only <=10°C, >4.8 km/h)
    heat_index(t_c, rh_pct)          NWS heat index in °C (valid >=26.7°C)
    humidity_summary(t_c, rh, wind)  all of the above + comfort label
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict

REPO = "https://github.com/Unidata/MetPy"
PACKAGE = "metpy"
PINNED_VERSION = "1.7.1"
LICENSE = "BSD-3-Clause"
LICENSE_VERIFIED = "GitHub API license.spdx_id == BSD-3-Clause (2026-12-18)"

try:  # optional dependency
    import metpy  # type: ignore
    from metpy.calc import dewpoint_from_relative_humidity as _dewpoint  # type: ignore
    from metpy.calc import heat_index as _heat_index  # type: ignore
    from metpy.calc import windchill as _windchill  # type: ignore
    from metpy.units import units  # type: ignore

    AVAILABLE = True
    LOAD_ERROR = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("metpy")
    except Exception:
        INSTALLED_VERSION = getattr(metpy, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    metpy = units = None  # type: ignore
    _dewpoint = _heat_index = _windchill = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _num(value: Any, name: str, low: float, high: float) -> float:
    try:
        v = float(value)
    except Exception as exc:
        raise ValueError(f"{name} must be a number") from exc
    if not low <= v <= high:
        raise ValueError(f"{name} must be within {low}..{high}")
    return v


def _c(value) -> float:
    return round(float(value.m_as("degC") if hasattr(value, "m_as") else value), 3)


def dewpoint(t_c: Any, rh_pct: Any) -> Dict[str, Any]:
    """Dewpoint temperature in °C (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"metpy not installed ({LOAD_ERROR})"}
    try:
        t = _num(t_c, "t_c", -60, 60)
        rh = _num(rh_pct, "rh_pct", 1, 100)
        value = _dewpoint(t * units.degC, rh * units.percent)
        out = _c(value)
        return {"ok": True, "t_c": t, "rh_pct": rh, "dewpoint_c": out,
                "engine": f"metpy {INSTALLED_VERSION}"}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def wind_chill(t_c: Any, wind_kmh: Any) -> Dict[str, Any]:
    """Wind chill temperature in °C (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"metpy not installed ({LOAD_ERROR})"}
    try:
        t = _num(t_c, "t_c", -60, 20)
        wind = _num(wind_kmh, "wind_kmh", 0, 200)
        if t > 10 or wind < 4.8:
            return {"ok": False, "error": "wind chill formula valid for t <= 10C and wind >= 4.8 km/h"}
        value = _windchill(t * units.degC, (wind * units.km / units.hr).to("m/s"))
        return {"ok": True, "t_c": t, "wind_kmh": wind, "windchill_c": _c(value),
                "engine": f"metpy {INSTALLED_VERSION}"}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def heat_index(t_c: Any, rh_pct: Any) -> Dict[str, Any]:
    """NWS heat index in °C (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"metpy not installed ({LOAD_ERROR})"}
    try:
        t = _num(t_c, "t_c", 26.7, 60)
        rh = _num(rh_pct, "rh_pct", 1, 100)
        value = _heat_index(t * units.degC, rh * units.percent)
        raw = value.m if hasattr(value, "m") else value
        try:
            out = round(float(raw[0] if hasattr(raw, "__len__") else raw), 3)
        except Exception:
            out = _c(value)
        return {"ok": True, "t_c": t, "rh_pct": rh, "heat_index_c": out,
                "engine": f"metpy {INSTALLED_VERSION}"}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def humidity_summary(t_c: Any, rh_pct: Any, wind_kmh: Any = 10) -> Dict[str, Any]:
    """Dewpoint + heat index + wind chill + comfort label (offline)."""
    dp = dewpoint(t_c, rh_pct)
    if not dp.get("ok"):
        return dp
    hi = heat_index(t_c, rh_pct)
    wc = wind_chill(t_c, wind_kmh)
    try:
        t = float(t_c)
    except Exception:
        t = None
    comfort = "cold" if t is not None and t < 10 else (
        "mild" if t is not None and t < 26.7 else "hot")
    return {"ok": True, "t_c": t, "rh_pct": float(rh_pct),
            "dewpoint_c": dp["dewpoint_c"],
            "heat_index_c": hi.get("heat_index_c") if hi.get("ok") else None,
            "windchill_c": wc.get("windchill_c") if wc.get("ok") else None,
            "comfort": comfort}


def info() -> Dict[str, Any]:
    return {
        "number": 343,
        "name": "MetPy",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["dewpoint", "wind_chill", "heat_index", "humidity_summary", "info"],
        "native_tools": ["metpy_dewpoint", "metpy_windchill", "metpy_heatindex",
                         "metpy_summary", "metpy_info"],
        "note": "real meteorology via installed BSD-3 package",
    }


def tool_dewpoint(t_c: Any, rh_pct: Any) -> Dict[str, Any]:
    return dewpoint(t_c, rh_pct)


def tool_windchill(t_c: Any, wind_kmh: Any) -> Dict[str, Any]:
    return wind_chill(t_c, wind_kmh)


def tool_heatindex(t_c: Any, rh_pct: Any) -> Dict[str, Any]:
    return heat_index(t_c, rh_pct)


def tool_summary(t_c: Any, rh_pct: Any, wind_kmh: Any = 10) -> Dict[str, Any]:
    return humidity_summary(t_c, rh_pct, wind_kmh)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "dewpoint", "wind_chill", "heat_index",
           "humidity_summary", "info", "tool_dewpoint", "tool_windchill",
           "tool_heatindex", "tool_summary", "tool_info"]

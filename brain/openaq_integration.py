"""OpenAQ — air-quality data contract (repo #321).

Upstream listed as https://github.com/open-aq/openaq-api-v2 — GitHub API returned
404 on 2026-12-10 (repo moved/renamed/deleted). This module is an **independent**
implementation of the public OpenAQ API conventions and the US-EPA AQI formula;
no upstream code is copied.

Ops (offline, deterministic)
    api_url(base, path, params)   OpenAQ URL builder (v2/v3 style)
    normalize_measurement(m)      measurement JSON -> compact record
    pm_aqi(parameter, value)      US-EPA AQI from PM2.5 / PM10 (real maths)
    info()

Safety
    * Fully offline; no API key needed here.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict

REPO = "https://github.com/open-aq/openaq-api-v2 (404 on 2026-12-10 — API contract only)"
LICENSE = "unverified (repo unavailable); independent API/formula implementation"

# US EPA breakpoints: (C_low, C_high, I_low, I_high) concentrations in µg/m³.
_BP = {
    "pm25": [(0.0, 12.0, 0, 50), (12.1, 35.4, 51, 100), (35.5, 55.4, 101, 150),
             (55.5, 150.4, 151, 200), (150.5, 250.4, 201, 300), (250.5, 500.4, 301, 500)],
    "pm10": [(0, 54, 0, 50), (55, 154, 51, 100), (155, 254, 101, 150),
             (255, 354, 151, 200), (355, 424, 201, 300), (425, 604, 301, 500)],
}


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def api_url(base: str, path: str = "/v2/measurements",
            params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Build an OpenAQ API URL (offline)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith("https://"):
        return {"ok": False, "error": "base must be https"}
    route = _text(path, 300)
    if not route.startswith("/"):
        return {"ok": False, "error": "path must start with /"}
    from urllib.parse import urlencode

    query = {str(k): _text(v, 200) for k, v in (params or {}).items() if v is not None}
    url = root + route + (("?" + urlencode(query)) if query else "")
    return {"ok": True, "url": url, "params": sorted(query)}


def normalize_measurement(item: Any) -> Dict[str, Any]:
    """Normalize an OpenAQ measurement record (offline)."""
    if not isinstance(item, dict):
        raise ValueError("measurement must be a mapping")
    value = item.get("value")
    try:
        numeric = float(value)
    except Exception:
        numeric = None
    coords = item.get("coordinates") if isinstance(item.get("coordinates"), dict) else {}
    return {
        "parameter": _text(item.get("parameter"), 40).lower(),
        "value": numeric,
        "unit": _text(item.get("unit"), 40),
        "date": _text(item.get("date") or item.get("datetime"), 40),
        "location": _text(item.get("location") or item.get("locationId"), 120),
        "city": _text(item.get("city"), 120),
        "country": _text(item.get("country"), 40),
        "lat": coords.get("latitude"),
        "lon": coords.get("longitude"),
    }


def pm_aqi(parameter: str, value: Any) -> Dict[str, Any]:
    """Compute US-EPA AQI from PM2.5 or PM10 concentration (offline)."""
    param = _text(parameter, 20).lower().replace(".", "").replace("_", "")
    if param not in _BP:
        return {"ok": False, "error": "parameter must be pm25 or pm10"}
    try:
        concentration = max(0.0, float(value))
    except Exception:
        return {"ok": False, "error": "value must be a number"}
    for c_low, c_high, i_low, i_high in _BP[param]:
        if concentration <= c_high:
            aqi = (i_high - i_low) / (c_high - c_low) * (concentration - c_low) + i_low
            level = ("Good" if aqi <= 50 else "Moderate" if aqi <= 100 else
                     "Unhealthy for Sensitive Groups" if aqi <= 150 else
                     "Unhealthy" if aqi <= 200 else
                     "Very Unhealthy" if aqi <= 300 else "Hazardous")
            return {"ok": True, "parameter": param, "concentration": concentration,
                    "aqi": int(round(aqi)), "level": level}
    return {"ok": True, "parameter": param, "concentration": concentration,
            "aqi": 500, "level": "Hazardous (beyond breakpoint)"}


def info() -> Dict[str, Any]:
    return {
        "number": 321,
        "name": "OpenAQ",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": "repo 404 on 2026-12-10; independent implementation",
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["api_url", "normalize_measurement", "pm_aqi", "info"],
        "native_tools": ["openaq_url", "openaq_measure", "openaq_aqi", "openaq_info"],
        "note": "US-EPA AQI formula implemented independently",
    }


def tool_url(base: str, path: str = "/v2/measurements", params: Any = None) -> Dict[str, Any]:
    if params is not None and not isinstance(params, dict):
        return {"ok": False, "error": "params must be a mapping"}
    return api_url(base, path, params)


def tool_measure(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "measurement": normalize_measurement(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_aqi(parameter: str, value: Any) -> Dict[str, Any]:
    return pm_aqi(parameter, value)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "api_url", "normalize_measurement", "pm_aqi",
           "info", "tool_url", "tool_measure", "tool_aqi", "tool_info"]

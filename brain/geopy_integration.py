"""geopy — geocoding + geodesy, native OKTIMAS integration (repo #587).

Upstream: https://github.com/geopy/geopy (MIT, verified via GitHub API
2026-12-06). Source is NOT vendored; installed PyPI package ``geopy==2.5.0``
is wrapped in offline-first OKTIMAS ops.

Ops (offline maths)
    validate_point(lat, lng)                    coordinate sanity
    distance(a, b, mode)                        geodesic / great-circle distance
    destination(lat, lng, bearing, km)          move along a bearing
    info()

Ops (network opt-in)
    geocode(query)                              Nominatim search
    reverse(lat, lng)                           Nominatim reverse lookup

Safety
    * Network opt-in per call (``allow_network=True``).
    * Nominatim user agent from ``OKTIMAS_GEOCODE_USER_AGENT`` (defaults to a
      clearly-labelled OKTIMAS agent); never returns secrets.
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, Optional, Tuple

REPO = "https://github.com/geopy/geopy"
PACKAGE = "geopy"
PINNED_VERSION = "2.5.0"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-06)"
DEFAULT_USER_AGENT = "oktimas-agent/1.0 (local geocoding; contact: Hassan)"
EARTH_RADIUS_KM = 6371.0088

try:  # optional dependency
    import geopy  # type: ignore
    from geopy.distance import geodesic, great_circle  # type: ignore
    from geopy.point import Point  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("geopy")
    except Exception:
        INSTALLED_VERSION = getattr(geopy, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    geopy = None  # type: ignore
    geodesic = great_circle = Point = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _coords(lat: Any, lng: Any) -> Tuple[float, float]:
    latitude = float(lat)
    longitude = float(lng)
    if not -90 <= latitude <= 90:
        raise ValueError("lat must be within -90..90")
    if not -180 <= longitude <= 180:
        raise ValueError("lng must be within -180..180")
    return latitude, longitude


def validate_point(lat: Any, lng: Any) -> Dict[str, Any]:
    """Validate a coordinate pair (offline)."""
    try:
        latitude, longitude = _coords(lat, lng)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "lat": latitude, "lng": longitude}


def distance(a: Any, b: Any, mode: str = "geodesic") -> Dict[str, Any]:
    """Distance between two points: ``a``/``b`` are (lat, lng) pairs (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"geopy not installed ({LOAD_ERROR})"}
    try:
        if not (isinstance(a, (list, tuple)) and len(a) == 2):
            return {"ok": False, "error": "a must be [lat, lng]"}
        if not (isinstance(b, (list, tuple)) and len(b) == 2):
            return {"ok": False, "error": "b must be [lat, lng]"}
        p1 = _coords(*a)
        p2 = _coords(*b)
        which = (mode or "geodesic").strip().lower()
        if which in ("great_circle", "great-circle", "circle"):
            result = great_circle(p1, p2)
            used = "great_circle"
        elif which in ("geodesic", "vincenty", "ellipsoid"):
            result = geodesic(p1, p2)
            used = "geodesic"
        else:
            return {"ok": False, "error": "mode must be geodesic or great_circle"}
        return {"ok": True, "mode": used, "meters": round(result.meters, 3),
                "km": round(result.km, 4), "miles": round(result.miles, 4),
                "nautical_miles": round(result.nautical, 4)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def destination(lat: Any, lng: Any, bearing_degrees: Any, distance_km: Any) -> Dict[str, Any]:
    """Point reached by travelling a distance along a bearing (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"geopy not installed ({LOAD_ERROR})"}
    try:
        start = Point(*_coords(lat, lng))
        bearing = float(bearing_degrees) % 360
        km = float(distance_km)
        if km < 0:
            return {"ok": False, "error": "distance_km must be >= 0"}
        moved = geodesic(kilometers=km).destination(start, bearing)
        return {"ok": True, "lat": round(moved.latitude, 6),
                "lng": round(moved.longitude, 6),
                "bearing": round(bearing, 3), "km": km}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _user_agent() -> str:
    return _text(os.getenv("OKTIMAS_GEOCODE_USER_AGENT") or DEFAULT_USER_AGENT, 200)


def _geocoder() -> Any:
    from geopy.geocoders import Nominatim  # type: ignore

    return Nominatim(user_agent=_user_agent(), timeout=10)


def geocode(query: str, *, allow_network: bool = False, geocoder: Any = None) -> Dict[str, Any]:
    """Forward geocode a place name via Nominatim (network opt-in)."""
    text = _text(query, 300)
    if len(text) < 2:
        return {"ok": False, "error": "query must be at least 2 characters"}
    if not allow_network:
        return {"ok": False, "error": "network disabled: pass allow_network=True (user-approved) to call Nominatim"}
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"geopy not installed ({LOAD_ERROR})"}
    try:
        location = (geocoder or _geocoder()).geocode(text)
        if location is None:
            return {"ok": True, "query": text, "found": False}
        return {"ok": True, "query": text, "found": True,
                "address": _text(location.address, 600),
                "lat": round(location.latitude, 6), "lng": round(location.longitude, 6)}
    except Exception as exc:
        return {"ok": False, "query": text, "error": f"{type(exc).__name__}: {exc}"}


def reverse(lat: Any, lng: Any, *, allow_network: bool = False,
            geocoder: Any = None) -> Dict[str, Any]:
    """Reverse geocode a coordinate via Nominatim (network opt-in)."""
    check = validate_point(lat, lng)
    if not check["ok"]:
        return check
    if not allow_network:
        return {"ok": False, "error": "network disabled: pass allow_network=True (user-approved) to call Nominatim"}
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"geopy not installed ({LOAD_ERROR})"}
    try:
        location = (geocoder or _geocoder()).reverse((check["lat"], check["lng"]))
        if location is None:
            return {"ok": True, "found": False, **check}
        return {"ok": True, "found": True, "address": _text(location.address, 600),
                "lat": check["lat"], "lng": check["lng"]}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 587,
        "name": "geopy",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "opt-in per call via allow_network=True (Nominatim)",
        "env_optional": ["OKTIMAS_GEOCODE_USER_AGENT"],
        "env_present": {"OKTIMAS_GEOCODE_USER_AGENT": bool(os.getenv("OKTIMAS_GEOCODE_USER_AGENT"))},
        "user_agent": _user_agent(),
        "ops": ["validate_point", "distance", "destination", "geocode", "reverse", "info"],
        "native_tools": ["geo_distance", "geo_point", "geo_geocode", "geo_info"],
    }


def tool_distance(a: Any, b: Any, mode: str = "geodesic") -> Dict[str, Any]:
    return distance(a, b, mode)


def tool_point(lat: Any, lng: Any) -> Dict[str, Any]:
    return validate_point(lat, lng)


def tool_geocode(query: str, allow_network: bool = False) -> Dict[str, Any]:
    return geocode(query, allow_network=allow_network)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "validate_point", "distance", "destination",
           "geocode", "reverse", "info", "tool_distance", "tool_point",
           "tool_geocode", "tool_info"]

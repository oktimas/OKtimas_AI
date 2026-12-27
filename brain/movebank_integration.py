"""Movebank — animal tracking data format (600-list #260).

Upstream: https://github.com/movebank/movebank-api-doc (docs repo; the list slug
`movebank/movebank-api` resolves here). License: **no license declared**
(GitHub API license: null, 2026-12-20). No code copied; independent parser for
the public Movebank **tracking CSV export** (timestamp + location-lat/long +
individual id) with haversine track statistics.

Ops (offline, deterministic)
    parse_tracks(csv_text)      rows -> per-individual tracks + distance/speed
    info()
"""

from __future__ import annotations

import csv
import io
import math
import re
from datetime import datetime, timezone
from typing import Any, Dict, List

REPO = "https://github.com/movebank/movebank-api-doc"
LICENSE = "none declared (GitHub license: null)"
LICENSE_VERIFIED = "GitHub API license: null (2026-12-20); independent CSV parser"
MAX_ROWS = 50_000
EARTH_RADIUS_KM = 6371.0088


def _text(value: Any, limit: int = 200) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _parse_ts(value: str):
    text = _text(value, 40)
    if not text:
        return None
    text = text.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(text)
    except Exception:
        return None


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in km."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def parse_tracks(payload: str) -> Dict[str, Any]:
    """Parse a Movebank tracking CSV into per-individual track summaries (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    reader = csv.DictReader(io.StringIO(payload.lstrip("\ufeff")))
    if not reader.fieldnames:
        return {"ok": False, "error": "empty CSV"}
    fields = {_text(f, 60).lower(): f for f in reader.fieldnames}
    lat_key = fields.get("location-lat") or fields.get("location_lat")
    lon_key = fields.get("location-long") or fields.get("location_long")
    if not lat_key or not lon_key:
        return {"ok": False, "error": "CSV needs location-lat and location-long columns"}
    id_key = (fields.get("individual-local-identifier") or
              fields.get("individual_local_identifier") or fields.get("individual-id"))
    ts_key = fields.get("timestamp") or fields.get("ts")
    tracks: Dict[str, Dict[str, Any]] = {}
    rows = 0
    for row in reader:
        if rows >= MAX_ROWS:
            break
        try:
            lat = float(row.get(lat_key) or "")
            lon = float(row.get(lon_key) or "")
        except Exception:
            continue
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            continue
        rows += 1
        ident = _text(row.get(id_key), 80) if id_key else ""
        ident = ident or "(unknown)"
        track = tracks.setdefault(ident, {"points": 0, "distance_km": 0.0,
                                          "start": "", "end": "", "_prev": None,
                                          "_last_ts": None})
        ts = _parse_ts(row.get(ts_key) or "") if ts_key else None
        prev = track["_prev"]
        if prev is not None:
            track["distance_km"] += haversine_km(prev[0], prev[1], lat, lon)
        track["_prev"] = (lat, lon)
        track["points"] += 1
        if ts is not None:
            iso = ts.isoformat()
            if not track["start"] or iso < track["start"]:
                track["start"] = iso
            if not track["end"] or iso > track["end"]:
                track["end"] = iso
    if not tracks:
        return {"ok": False, "error": "no valid location rows found"}
    out: List[Dict[str, Any]] = []
    for ident, track in tracks.items():
        duration_h = None
        start, end = track["start"], track["end"]
        if start and end:
            try:
                duration_h = round((datetime.fromisoformat(end) -
                                    datetime.fromisoformat(start)).total_seconds() / 3600.0, 3)
            except Exception:
                duration_h = None
        speed = None
        if duration_h and duration_h > 0:
            speed = round(track["distance_km"] / duration_h, 3)
        out.append({"individual": ident, "points": track["points"],
                    "distance_km": round(track["distance_km"], 3),
                    "duration_hours": duration_h, "avg_speed_kmh": speed,
                    "start": start, "end": end})
    out.sort(key=lambda r: -r["distance_km"])
    return {"ok": True, "rows": rows, "individuals": len(out), "tracks": out[:200]}


def info() -> Dict[str, Any]:
    return {
        "number": 260,
        "name": "Movebank (tracking CSV)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_tracks", "info"],
        "native_tools": ["movebank_tracks", "movebank_info"],
        "limits": {"max_rows": MAX_ROWS},
        "note": "independent CSV parser + haversine distance; no code copied",
    }


def tool_tracks(payload: str) -> Dict[str, Any]:
    return parse_tracks(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "haversine_km", "parse_tracks", "info",
           "tool_tracks", "tool_info"]

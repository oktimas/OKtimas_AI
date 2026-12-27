"""SunSpec models — model definition format (600-list #305).

Upstream: https://github.com/sunspec/models (Apache-2.0, verified via GitHub API
2026-12-16). Independent implementation of the public SunSpec **model definition
JSON** format (model id + points with offsets/types/units). No code copied.

Ops (offline, deterministic)
    parse_model(payload)          one model JSON -> normalized points
    find_point(model, name)       point lookup with offset/units
    info()
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/sunspec/models"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-16)"
MAX_POINTS = 1_000


def _text(value: Any, limit: int = 200) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def parse_model(payload: Any) -> Dict[str, Any]:
    """Parse a SunSpec model definition JSON (offline)."""
    if isinstance(payload, str):
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    if not isinstance(data, dict):
        return {"ok": False, "error": "model must be an object"}
    model_id = data.get("group") or data.get("id") or data.get("model_id")
    try:
        model_int = int(model_id)
    except Exception:
        return {"ok": False, "error": "model has no numeric id/group"}
    name = _text(data.get("name"), 200)
    raw_points = data.get("points") or []
    if not isinstance(raw_points, list):
        return {"ok": False, "error": "points must be a list"}
    points: List[Dict[str, Any]] = []
    for point in raw_points[:MAX_POINTS]:
        if not isinstance(point, dict):
            continue
        points.append({
            "name": _text(point.get("name"), 120),
            "type": _text(point.get("type"), 40),
            "size": point.get("size"),
            "offset": point.get("offset"),
            "units": _text(point.get("units"), 40),
            "mandatory": _text(point.get("mandatory"), 10),
            "description": _text(point.get("description"), 300)[:200],
        })
    offsets = [p["offset"] for p in points if isinstance(p.get("offset"), int)]
    return {"ok": True, "model_id": model_int, "name": name,
            "points": points, "point_count": len(points),
            "point_span": (max(offsets) - min(offsets) + 1) if offsets else 0}


def find_point(model: Any, name: str) -> Dict[str, Any]:
    """Lookup a point by name in a parsed model (offline)."""
    if not isinstance(model, dict) or "points" not in model:
        return {"ok": False, "error": "model must be a parsed model"}
    wanted = _text(name, 120).casefold()
    if not wanted:
        return {"ok": False, "error": "name is required"}
    for point in model["points"]:
        if _text(point.get("name"), 120).casefold() == wanted:
            return {"ok": True, "point": point, "model_id": model.get("model_id")}
    return {"ok": False, "error": f"point {wanted} not found"}


def info() -> Dict[str, Any]:
    return {
        "number": 305,
        "name": "SunSpec Models",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_model", "find_point", "info"],
        "native_tools": ["sunspec_model", "sunspec_point", "sunspec_info"],
        "limits": {"max_points": MAX_POINTS},
        "note": "independent model-definition JSON parser; no code copied",
    }


def tool_model(payload: Any) -> Dict[str, Any]:
    return parse_model(payload)


def tool_point(model: Any, name: str) -> Dict[str, Any]:
    return find_point(model, name)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_model", "find_point", "info",
           "tool_model", "tool_point", "tool_info"]

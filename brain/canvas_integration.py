"""Canvas LMS — gradebook contract (repo #586).

Upstream: https://github.com/instructure/canvas-lms
License: **AGPL-3.0** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module independently implements the public assignment/gradebook
contract (weighted group totals) and the REST URL convention.

Ops (offline, deterministic)
    weighted_grade(groups)        weighted total from assignment groups
    normalize_assignment(a)       assignment JSON -> compact record
    api_url(base, path, params)   /api/v1 URL builder (token never built in)
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List
from urllib.parse import urlencode

REPO = "https://github.com/instructure/canvas-lms"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-10); no code copied"


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def weighted_grade(groups: Any) -> Dict[str, Any]:
    """Weighted grade from assignment groups (offline).

    Each group: {"name": "Homework", "weight": 30, "score": 85, "possible": 100}
    or {"name": ..., "weight": 30, "grades": [{"score": 18, "possible": 20}, ...]}
    """
    if not isinstance(groups, (list, tuple)) or not groups:
        return {"ok": False, "error": "groups must be a non-empty list"}
    rows: List[Dict[str, Any]] = []
    total_weight = 0.0
    weighted_sum = 0.0
    for index, group in enumerate(groups):
        if not isinstance(group, dict):
            return {"ok": False, "error": f"groups[{index}] must be a mapping"}
        name = _text(group.get("name"), 120) or f"group{index}"
        try:
            weight = float(group.get("weight") or 0)
        except Exception:
            return {"ok": False, "error": f"groups[{index}].weight must be numeric"}
        if weight < 0:
            return {"ok": False, "error": f"groups[{index}].weight must be >= 0"}
        if "score" in group and "possible" in group:
            try:
                score = float(group["score"])
                possible = float(group["possible"])
            except Exception:
                return {"ok": False, "error": f"groups[{index}] score/possible must be numeric"}
        else:
            marks = group.get("grades") or []
            if not isinstance(marks, list):
                return {"ok": False, "error": f"groups[{index}].grades must be a list"}
            score = 0.0
            possible = 0.0
            for mark in marks:
                if not isinstance(mark, dict):
                    continue
                try:
                    score += float(mark.get("score") or 0)
                    possible += float(mark.get("possible") or 0)
                except Exception:
                    continue
        pct = round(100.0 * score / possible, 3) if possible > 0 else None
        rows.append({"group": name, "weight": weight,
                     "score": round(score, 3), "possible": round(possible, 3),
                     "percent": pct})
        if possible > 0:
            total_weight += weight
            weighted_sum += weight * (score / possible)
    if total_weight <= 0:
        return {"ok": False, "error": "no gradable groups (possible > 0)",
                "groups": rows}
    overall = round(100.0 * weighted_sum / total_weight, 3)
    return {"ok": True, "overall_percent": overall, "graded_weight": total_weight,
            "groups": rows}


def normalize_assignment(item: Any) -> Dict[str, Any]:
    """Normalize a Canvas assignment object (offline)."""
    if not isinstance(item, dict):
        raise ValueError("assignment must be a mapping")
    try:
        points = float(item.get("points_possible") or 0)
    except Exception:
        points = 0.0
    return {
        "id": item.get("id"),
        "name": _text(item.get("name"), 300),
        "points_possible": round(points, 3),
        "due_at": _text(item.get("due_at"), 40),
        "published": bool(item.get("published")),
        "submission_types": [_text(t, 40) for t in (item.get("submission_types") or [])][:10],
        "group_id": item.get("assignment_group_id"),
    }


def api_url(base: str, path: str = "/api/v1/courses",
            params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Build a Canvas API URL (offline)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith("https://"):
        return {"ok": False, "error": "base must be https"}
    route = _text(path, 300)
    if not route.startswith("/api/v1/"):
        return {"ok": False, "error": "path must start with /api/v1/"}
    query = {str(k): _text(v, 200) for k, v in (params or {}).items() if v is not None}
    url = root + route + (("?" + urlencode(query)) if query else "")
    return {"ok": True, "url": url, "params": sorted(query)}


def info() -> Dict[str, Any]:
    return {
        "number": 586,
        "name": "Canvas LMS",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["weighted_grade", "normalize_assignment", "api_url", "info"],
        "native_tools": ["canvas_grade", "canvas_assignment", "canvas_url", "canvas_info"],
        "note": "independent gradebook/API contract; AGPL code not copied",
    }


def tool_grade(groups: Any) -> Dict[str, Any]:
    return weighted_grade(groups)


def tool_assignment(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "assignment": normalize_assignment(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_url(base: str, path: str = "/api/v1/courses", params: Any = None) -> Dict[str, Any]:
    if params is not None and not isinstance(params, dict):
        return {"ok": False, "error": "params must be a mapping"}
    return api_url(base, path, params)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "weighted_grade", "normalize_assignment",
           "api_url", "info", "tool_grade", "tool_assignment", "tool_url", "tool_info"]

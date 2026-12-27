"""Kimai — time-tracking export contract (repo #1).

Upstream: https://github.com/kimai/kimai
License: **AGPL-3.0** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module is an independent parser for Kimai's public CSV export and
its REST URL convention.

Ops (offline, deterministic)
    parse_timesheets_csv(text)      Kimai CSV export -> normalized rows
    totals(rows, field)             seconds per project/activity/user/customer
    api_url(base, path, params)     /api/... URL builder (token never built in)
    info()

Safety
    * Fully offline; no server needed.
    * Input caps (2 MB, 10,000 rows); errors -> {"ok": False}.
"""

from __future__ import annotations

import csv
import io
import re
from typing import Any, Dict, List
from urllib.parse import urlencode

REPO = "https://github.com/kimai/kimai"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-10); no code copied"
MAX_TEXT = 2_000_000
MAX_ROWS = 10_000
_FIELDS = {"date": ("date",), "duration": ("duration", "time"),
           "project": ("project",), "activity": ("activity",),
           "user": ("user", "username"), "customer": ("customer", "client"),
           "description": ("description", "note")}


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _duration_seconds(value: Any) -> int:
    text = _text(value, 20)
    if not text:
        return 0
    if ":" in text:
        parts = text.split(":")
        try:
            nums = [int(p) for p in parts]
        except Exception:
            return 0
        if len(nums) == 3:
            return nums[0] * 3600 + nums[1] * 60 + nums[2]
        if len(nums) == 2:
            return nums[0] * 60 + nums[1]
        return 0
    try:
        return int(float(text) * 60)  # decimal hours fallback
    except Exception:
        return 0


def _pick(header: Dict[str, str], key: str) -> str:
    for name in _FIELDS[key]:
        if name in header:
            return header[name]
    return ""


def parse_timesheets_csv(payload: str) -> Dict[str, Any]:
    """Parse a Kimai timesheet CSV export (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    reader = csv.DictReader(io.StringIO(payload.lstrip("\ufeff")))
    if not reader.fieldnames:
        return {"ok": False, "error": "empty CSV"}
    header = {_text(name, 80).casefold(): name for name in reader.fieldnames}
    if "duration" not in header and "time" not in header:
        return {"ok": False, "error": "missing duration column"}
    rows: List[Dict[str, Any]] = []
    total = 0
    for index, raw in enumerate(reader):
        if index >= MAX_ROWS:
            break
        rows.append({
            "date": _text(raw.get(_pick(header, "date")), 40),
            "duration_seconds": _duration_seconds(raw.get(_pick(header, "duration"))),
            "project": _text(raw.get(_pick(header, "project")), 200),
            "activity": _text(raw.get(_pick(header, "activity")), 200),
            "user": _text(raw.get(_pick(header, "user")), 120),
            "customer": _text(raw.get(_pick(header, "customer")), 200),
            "description": _text(raw.get(_pick(header, "description")), 500),
        })
        total += rows[-1]["duration_seconds"]
    return {"ok": True, "count": len(rows), "total_seconds": total,
            "total_hours": round(total / 3600, 2), "rows": rows}


def totals(rows: Any, field: str = "project") -> Dict[str, Any]:
    """Seconds per field (project/activity/user/customer) (offline)."""
    if not isinstance(rows, (list, tuple)):
        return {"ok": False, "error": "rows must be a list"}
    key = _text(field, 40)
    if key not in ("project", "activity", "user", "customer"):
        return {"ok": False, "error": "field must be project/activity/user/customer"}
    tally: Dict[str, int] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        name = _text(row.get(key), 200) or "(none)"
        tally[name] = tally.get(name, 0) + int(row.get("duration_seconds") or 0)
    ordered = sorted(tally.items(), key=lambda kv: (-kv[1], kv[0]))
    return {"ok": True, "field": key,
            "totals": [{"value": k, "seconds": v, "hours": round(v / 3600, 2)}
                       for k, v in ordered[:50]]}


def api_url(base: str, path: str = "/api/timesheets", params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Build a Kimai API URL (offline; token is never part of this helper)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith(("http://", "https://")):
        return {"ok": False, "error": "base must be http(s)"}
    route = _text(path, 200)
    if not route.startswith("/api/"):
        return {"ok": False, "error": "path must start with /api/"}
    query = {str(k): _text(v, 200) for k, v in (params or {}).items() if v is not None}
    url = root + route + (("?" + urlencode(query)) if query else "")
    return {"ok": True, "url": url, "params": sorted(query)}


def info() -> Dict[str, Any]:
    return {
        "number": 1,
        "name": "Kimai",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_timesheets_csv", "totals", "api_url", "info"],
        "native_tools": ["kimai_parse", "kimai_totals", "kimai_url", "kimai_info"],
        "limits": {"max_rows": MAX_ROWS},
        "note": "independent CSV/API-contract implementation; AGPL code not copied",
    }


def tool_parse(payload: str) -> Dict[str, Any]:
    return parse_timesheets_csv(payload)


def tool_totals(rows: Any, field: str = "project") -> Dict[str, Any]:
    return totals(rows, field)


def tool_url(base: str, path: str = "/api/timesheets", params: Any = None) -> Dict[str, Any]:
    if params is not None and not isinstance(params, dict):
        return {"ok": False, "error": "params must be a mapping"}
    return api_url(base, path, params)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_timesheets_csv", "totals", "api_url",
           "info", "tool_parse", "tool_totals", "tool_url", "tool_info"]

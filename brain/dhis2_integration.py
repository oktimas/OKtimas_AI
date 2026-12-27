"""DHIS2 — health data contract (repo #371).

Upstream: https://github.com/dhis2/dhis2-android-capture-app (BSD-3-Clause,
verified via GitHub API 2026-12-10). Independent implementation of DHIS2's public
dataValueSet / analytics contracts; no upstream code is copied.

Ops (offline, deterministic)
    data_value_set(data_set, period, org_unit, values)   validated payload
    analytics_url(base, dx, ou, pe, ...)                 analytics URL builder
    info()

Safety
    * Fully offline; no DHIS2 server needed.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List
from urllib.parse import urlencode

REPO = "https://github.com/dhis2/dhis2-android-capture-app"
LICENSE = "BSD-3-Clause"
LICENSE_VERIFIED = "GitHub API license.spdx_id == BSD-3-Clause (2026-12-10)"
MAX_VALUES = 5_000


def _text(value: Any, limit: int = 200) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def data_value_set(data_set: str, period: str, org_unit: str,
                   values: Any) -> Dict[str, Any]:
    """Build a DHIS2 analytics dataValueSet payload (offline)."""
    ds = _text(data_set, 60)
    pe = _text(period, 20)
    ou = _text(org_unit, 60)
    if not ds:
        return {"ok": False, "error": "data_set is required"}
    if not re.match(r"^\d{4}(\d{2})?$|^\d{4}(Q[1-4]|S[12]|W\d{1,2})$", pe):
        return {"ok": False, "error": "period must be YYYY, YYYYMM, YYYYQn, YYYYSn or YYYYWn"}
    if not ou:
        return {"ok": False, "error": "org_unit is required"}
    if not isinstance(values, (list, tuple)) or not values:
        return {"ok": False, "error": "values must be a non-empty list"}
    rows: List[Dict[str, str]] = []
    for idx, item in enumerate(values[:MAX_VALUES]):
        if not isinstance(item, dict):
            return {"ok": False, "error": f"values[{idx}] must be a mapping"}
        element = _text(item.get("dataElement") or item.get("data_element"), 60)
        if not element:
            return {"ok": False, "error": f"values[{idx}] needs dataElement"}
        value = item.get("value")
        if value is None:
            return {"ok": False, "error": f"values[{idx}] needs value"}
        rows.append({"dataElement": element, "value": _text(value, 80)})
    payload = {"dataSet": ds, "period": pe, "orgUnit": ou, "dataValues": rows}
    return {"ok": True, "payload": payload, "count": len(rows),
            "endpoint": "/api/dataValueSets"}


def analytics_url(base: str, dx: str, ou: str = "USER_ORGUNIT",
                  pe: str = "LAST_12_MONTHS") -> Dict[str, Any]:
    """Build a DHIS2 /api/analytics URL (offline)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith(("http://", "https://")):
        return {"ok": False, "error": "base must be http(s)"}
    data_x = _text(dx, 200)
    org = _text(ou, 200)
    period = _text(pe, 60)
    if not data_x or not org or not period:
        return {"ok": False, "error": "dx, ou and pe are required"}
    query = urlencode({
        "dimension": [f"dx:{data_x}", f"ou:{org}", f"pe:{period}"],
    }, doseq=True)
    return {"ok": True, "url": f"{root}/api/analytics.json?{query}",
            "dx": data_x, "ou": org, "pe": period}


def info() -> Dict[str, Any]:
    return {
        "number": 371,
        "name": "DHIS2 Android Capture",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["data_value_set", "analytics_url", "info"],
        "native_tools": ["dhis2_payload", "dhis2_url", "dhis2_info"],
        "limits": {"max_values": MAX_VALUES},
        "note": "independent dataValueSet/analytics contract implementation",
    }


def tool_payload(data_set: str, period: str, org_unit: str, values: Any) -> Dict[str, Any]:
    return data_value_set(data_set, period, org_unit, values)


def tool_url(base: str, dx: str, ou: str = "USER_ORGUNIT",
             pe: str = "LAST_12_MONTHS") -> Dict[str, Any]:
    return analytics_url(base, dx, ou, pe)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "data_value_set", "analytics_url", "info",
           "tool_payload", "tool_url", "tool_info"]

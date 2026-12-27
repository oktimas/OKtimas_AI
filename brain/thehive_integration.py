"""TheHive — incident/alert contract (600-list #470).

Upstream: https://github.com/TheHive-Project/TheHive
License: **AGPL-3.0** (verified via GitHub API 2026-12-10; repo archived, product
now commercial). No code is copied; this module independently builds/parses the
public TheHive v4-style alert JSON payload.

Ops (offline, deterministic)
    alert_payload(title, severity, ...)   alert create body
    normalize_alert(alert)                alert JSON -> record
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/TheHive-Project/TheHive"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-10); no code copied"
SEVERITIES = {1: "low", 2: "medium", 3: "high", 4: "critical"}


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def alert_payload(title: str, severity: Any = 2, source: str = "",
                  description: str = "", tags: Any = None,
                  observables: Any = None) -> Dict[str, Any]:
    """Build a TheHive alert create payload (offline)."""
    name = _text(title, 300)
    if not name:
        return {"ok": False, "error": "title is required"}
    try:
        sev = int(severity)
    except Exception:
        return {"ok": False, "error": "severity must be an integer 1..4"}
    if sev not in SEVERITIES:
        return {"ok": False, "error": "severity must be 1 (low) .. 4 (critical)"}
    payload: Dict[str, Any] = {"title": name,
                               "severity": sev,
                               "type": "external",
                               "source": _text(source, 120) or "oktimas"}
    if description:
        payload["description"] = _text(description, 4000)
    tag_list: List[str] = []
    if isinstance(tags, (list, tuple)):
        tag_list = [_text(t, 60) for t in tags if _text(t, 60)][:20]
    if tag_list:
        payload["tags"] = tag_list
    obs: List[Dict[str, Any]] = []
    for item in (observables or [])[:100] if isinstance(observables, (list, tuple)) else []:
        if not isinstance(item, dict):
            continue
        kind = _text(item.get("dataType") or item.get("type"), 40)
        value = _text(item.get("data") or item.get("value"), 400)
        if kind and value:
            obs.append({"dataType": kind, "data": value,
                        "tlp": int(item.get("tlp") or 2)})
    if obs:
        payload["observables"] = obs
    return {"ok": True, "payload": payload, "endpoint": "/api/v1/alert"}


def normalize_alert(item: Any) -> Dict[str, Any]:
    """Normalize a TheHive alert object (offline)."""
    if not isinstance(item, dict):
        raise ValueError("alert must be a mapping")
    try:
        sev = int(item.get("severity") or 0)
    except Exception:
        sev = 0
    return {
        "id": _text(item.get("_id") or item.get("id"), 80),
        "title": _text(item.get("title"), 300),
        "severity": sev,
        "severity_label": SEVERITIES.get(sev, "unknown"),
        "status": _text(item.get("status"), 40),
        "source": _text(item.get("source"), 120),
        "tags": [_text(t, 60) for t in (item.get("tags") or [])][:20],
        "observables": len(item.get("observables") or []),
        "created_at": _text(item.get("createdAt") or item.get("created_at"), 40),
    }


def info() -> Dict[str, Any]:
    return {
        "number": 470,
        "name": "TheHive",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["alert_payload", "normalize_alert", "info"],
        "native_tools": ["hive_alert", "hive_normalize", "hive_info"],
        "note": "independent alert contract; AGPL code not copied (upstream archived)",
    }


def tool_alert(title: str, severity: Any = 2, source: str = "",
               description: str = "", tags: Any = None,
               observables: Any = None) -> Dict[str, Any]:
    return alert_payload(title, severity, source, description, tags, observables)


def tool_normalize(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "alert": normalize_alert(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "SEVERITIES", "alert_payload", "normalize_alert",
           "info", "tool_alert", "tool_normalize", "tool_info"]

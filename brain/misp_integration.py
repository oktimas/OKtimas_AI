"""MISP — event/attribute format (600-list #472).

Upstream: https://github.com/MISP/MISP
License: **AGPL-3.0** (verified via GitHub API 2026-12-10). No code is copied;
this module independently parses MISP's public event/attribute JSON.

Ops (offline, deterministic)
    normalize_event(event)      event JSON -> compact record
    attribute_summary(events)   IOC types/categories + counts
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/MISP/MISP"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-10); no code copied"
MAX_EVENTS = 5_000
THREAT_LEVELS = {1: "high", 2: "medium", 3: "low", 4: "undefined"}


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def normalize_event(item: Any) -> Dict[str, Any]:
    """Normalize a MISP event object (offline)."""
    if not isinstance(item, dict):
        raise ValueError("event must be a mapping")
    inner = item.get("Event") if isinstance(item.get("Event"), dict) else item
    attributes = inner.get("Attribute")
    if not isinstance(attributes, list):
        attributes = []
    org = inner.get("Org") if isinstance(inner.get("Org"), dict) else {}
    try:
        level = int(inner.get("threat_level_id") or 4)
    except Exception:
        level = 4
    return {
        "uuid": _text(inner.get("uuid"), 80),
        "info": _text(inner.get("info"), 300),
        "date": _text(inner.get("date"), 40),
        "org": _text(org.get("name") or inner.get("Orgc"), 200),
        "threat_level": THREAT_LEVELS.get(level, "undefined"),
        "published": bool(inner.get("published")),
        "attributes": len(attributes),
        "tags": [_text(t.get("name") if isinstance(t, dict) else t, 80)
                 for t in (inner.get("Tag") or [])][:20],
    }


def attribute_summary(events: Any) -> Dict[str, Any]:
    """Summarize IOC attributes across MISP events (offline)."""
    if not isinstance(events, (list, tuple)):
        return {"ok": False, "error": "events must be a list"}
    by_type: Dict[str, int] = {}
    by_category: Dict[str, int] = {}
    values: List[Dict[str, str]] = []
    total = 0
    for item in list(events)[:MAX_EVENTS]:
        if not isinstance(item, dict):
            continue
        inner = item.get("Event") if isinstance(item.get("Event"), dict) else item
        for attr in inner.get("Attribute") or []:
            if not isinstance(attr, dict):
                continue
            total += 1
            kind = _text(attr.get("type"), 60) or "(unknown)"
            by_type[kind] = by_type.get(kind, 0) + 1
            category = _text(attr.get("category"), 80) or "(unknown)"
            by_category[category] = by_category.get(category, 0) + 1
            if len(values) < 200:
                values.append({"type": kind, "value": _text(attr.get("value"), 300),
                               "category": category})

    def top(mapping: Dict[str, int], limit: int = 20) -> List[Dict[str, Any]]:
        return [{"value": k, "count": v}
                for k, v in sorted(mapping.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]]

    return {"ok": True, "attributes": total,
            "by_type": top(by_type), "by_category": top(by_category),
            "values": values}


def info() -> Dict[str, Any]:
    return {
        "number": 472,
        "name": "MISP",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["normalize_event", "attribute_summary", "info"],
        "native_tools": ["misp_event", "misp_attributes", "misp_info"],
        "limits": {"max_events": MAX_EVENTS},
        "note": "independent event/attribute JSON parser; AGPL code not copied",
    }


def tool_event(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "event": normalize_event(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_attributes(events: Any) -> Dict[str, Any]:
    return attribute_summary(events)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "THREAT_LEVELS", "normalize_event",
           "attribute_summary", "info", "tool_event", "tool_attributes", "tool_info"]

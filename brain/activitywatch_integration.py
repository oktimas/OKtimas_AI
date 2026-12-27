"""ActivityWatch — automated time tracking data (repos #4/#5/#6).

Upstream: https://github.com/ActivityWatch/activitywatch (MPL-2.0), aw-server (#6),
aw-webui (#5). License: **MPL-2.0** (verified via GitHub API 2026-12-10) — file-level
copyleft; this module is an independent implementation of AW's bucket/event JSON
contract, so no upstream code is copied. MPL notice is recorded for honesty.

Ops (offline, deterministic)
    parse_buckets(payload)        aw buckets JSON -> normalized buckets/events
    top_apps(buckets, limit)      seconds per app (window events)
    top_titles(buckets, limit)    seconds per window title
    afk_split(buckets)           active vs afk seconds (afkstatus bucket)
    info()

Safety
    * Fully offline; no server needed (works on `aw_server` exports).
    * Input caps (5 MB, 20,000 events); errors -> {"ok": False}.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Tuple

REPO = "https://github.com/ActivityWatch/activitywatch"
LICENSE = "MPL-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MPL-2.0 (2026-12-10)"
MAX_EVENTS = 20_000
MAX_TEXT = 5_000_000


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _seconds(value: Any) -> float:
    try:
        return max(0.0, float(value))
    except Exception:
        return 0.0


def parse_buckets(payload: Any) -> Dict[str, Any]:
    """Parse ActivityWatch buckets JSON (string or decoded list)."""
    if isinstance(payload, str):
        if len(payload) > MAX_TEXT:
            return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
        try:
            data = json.loads(payload or "[]")
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    if isinstance(data, dict):
        # aw-server may return {"buckets": [...]} or a single bucket
        data = data.get("buckets") if isinstance(data.get("buckets"), list) else [data]
    if not isinstance(data, list):
        return {"ok": False, "error": "payload must be a list of buckets"}
    buckets: List[Dict[str, Any]] = []
    total_events = 0
    for bucket in data:
        if not isinstance(bucket, dict):
            continue
        events: List[Dict[str, Any]] = []
        for event in bucket.get("events") or []:
            if not isinstance(event, dict) or total_events >= MAX_EVENTS:
                continue
            data_field = event.get("data") if isinstance(event.get("data"), dict) else {}
            events.append({
                "timestamp": _text(event.get("timestamp"), 40),
                "duration": round(_seconds(event.get("duration")), 3),
                "app": _text(data_field.get("app"), 200),
                "title": _text(data_field.get("title"), 400),
                "status": _text(data_field.get("status"), 40).lower(),
            })
            total_events += 1
        buckets.append({
            "id": _text(bucket.get("id"), 200),
            "type": _text(bucket.get("type"), 80),
            "client": _text(bucket.get("client"), 80),
            "hostname": _text(bucket.get("hostname"), 120),
            "event_count": len(events),
            "events": events,
        })
    return {"ok": True, "buckets": buckets, "bucket_count": len(buckets),
            "event_count": total_events}


def _sum_by(buckets: List[Dict[str, Any]], field: str, only_active: bool = True
            ) -> Dict[str, float]:
    totals: Dict[str, float] = {}
    for bucket in buckets:
        bucket_type = _text(bucket.get("type"), 80).lower()
        # afkstatus buckets carry no app/title — never count them as app time
        if bucket_type == "afkstatus":
            continue
        for event in bucket.get("events") or []:
            if only_active and event.get("status") == "afk":
                continue
            key = _text(event.get(field), 200) or "(unknown)"
            totals[key] = totals.get(key, 0.0) + float(event.get("duration") or 0)
    return totals


def top_apps(buckets: Any, limit: int = 10) -> Dict[str, Any]:
    """Top applications by tracked seconds (window buckets)."""
    parsed = buckets if isinstance(buckets, dict) and buckets.get("ok") else parse_buckets(buckets)
    if not parsed.get("ok"):
        return parsed
    totals = _sum_by(parsed["buckets"], "app")
    ordered = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    cap = max(1, min(int(limit or 10), 100))
    return {"ok": True, "apps": [{"app": k, "seconds": round(v, 1),
                                  "minutes": round(v / 60, 1)} for k, v in ordered[:cap]],
            "total_seconds": round(sum(totals.values()), 1)}


def top_titles(buckets: Any, limit: int = 10) -> Dict[str, Any]:
    """Top window titles by tracked seconds."""
    parsed = buckets if isinstance(buckets, dict) and buckets.get("ok") else parse_buckets(buckets)
    if not parsed.get("ok"):
        return parsed
    totals = _sum_by(parsed["buckets"], "title")
    ordered = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    cap = max(1, min(int(limit or 10), 100))
    return {"ok": True, "titles": [{"title": k, "seconds": round(v, 1)} for k, v in ordered[:cap]]}


def afk_split(buckets: Any) -> Dict[str, Any]:
    """Active vs AFK seconds from afkstatus buckets."""
    parsed = buckets if isinstance(buckets, dict) and buckets.get("ok") else parse_buckets(buckets)
    if not parsed.get("ok"):
        return parsed
    active = afk = 0.0
    for bucket in parsed["buckets"]:
        for event in bucket.get("events") or []:
            status = _text(event.get("status"), 40).lower()
            duration = float(event.get("duration") or 0)
            if status == "afk":
                afk += duration
            elif status == "not-afk":
                active += duration
    total = active + afk
    return {"ok": True, "active_seconds": round(active, 1),
            "afk_seconds": round(afk, 1), "total_seconds": round(total, 1),
            "active_ratio": round(active / total, 3) if total else 0.0}


def info() -> Dict[str, Any]:
    return {
        "numbers": [4, 5, 6],
        "name": "ActivityWatch",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_buckets", "top_apps", "top_titles", "afk_split", "info"],
        "native_tools": ["aw_parse", "aw_top_apps", "aw_top_titles", "aw_afk", "aw_info"],
        "limits": {"max_events": MAX_EVENTS},
        "note": "independent bucket/event contract implementation; MPL-2.0 notice kept",
    }


def tool_parse(payload: Any) -> Dict[str, Any]:
    return parse_buckets(payload)


def tool_top_apps(payload: Any, limit: int = 10) -> Dict[str, Any]:
    return top_apps(payload, limit)


def tool_top_titles(payload: Any, limit: int = 10) -> Dict[str, Any]:
    return top_titles(payload, limit)


def tool_afk(payload: Any) -> Dict[str, Any]:
    return afk_split(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_buckets", "top_apps", "top_titles",
           "afk_split", "info", "tool_parse", "tool_top_apps", "tool_top_titles",
           "tool_afk", "tool_info"]

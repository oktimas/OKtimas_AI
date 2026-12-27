"""OpenLEADR / OpenADR 2.0b — demand-response message contract (repo #304).

Upstream: https://github.com/OpenLEADR/openleadr-python
License: **Apache-2.0** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module is an independent builder/parser for the public OpenADR
2.0b oadrDistributeEvent message shape (JSON projection used by VTNs).

Ops (offline, deterministic)
    distribute_event(ven_id, request_id, events)   validated message envelope
    parse_events(payload)                          events -> compact records
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/OpenLEADR/openleadr-python"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-10)"
MAX_EVENTS = 200
DURATION_RE = re.compile(r"^PT(\d+H)?(\d+M)?(\d+S)?$|^P(\d+D)$")


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def distribute_event(ven_id: str, request_id: str, events: Any) -> Dict[str, Any]:
    """Build an oadrDistributeEvent envelope (offline)."""
    ven = _text(ven_id, 120)
    req = _text(request_id, 120)
    if not ven:
        return {"ok": False, "error": "ven_id is required"}
    if not req:
        return {"ok": False, "error": "request_id is required"}
    if not isinstance(events, (list, tuple)) or not events:
        return {"ok": False, "error": "events must be a non-empty list"}
    built: List[Dict[str, Any]] = []
    for index, event in enumerate(events[:MAX_EVENTS]):
        if not isinstance(event, dict):
            return {"ok": False, "error": f"events[{index}] must be a mapping"}
        event_id = _text(event.get("event_id"), 120)
        if not event_id:
            return {"ok": False, "error": f"events[{index}].event_id is required"}
        start = _text(event.get("start"), 40)
        if not start:
            return {"ok": False, "error": f"events[{index}].start is required"}
        duration = _text(event.get("duration") or "PT1H", 40)
        if not DURATION_RE.match(duration):
            return {"ok": False, "error": f"events[{index}].duration must be ISO-8601 (PT1H)"}
        signals = event.get("signals") or [{"name": "SIMPLE", "value": "0", "unit": "x"}]
        if not isinstance(signals, list):
            return {"ok": False, "error": f"events[{index}].signals must be a list"}
        built.append({
            "event_id": event_id,
            "modification_number": int(event.get("modification_number") or 0),
            "start": start,
            "duration": duration,
            "signals": [
                {"name": _text(s.get("name"), 40) or "SIMPLE",
                 "value": _text(s.get("value"), 40),
                 "unit": _text(s.get("unit"), 40) or "x"}
                for s in signals[:10] if isinstance(s, dict)
            ],
        })
    payload = {"type": "oadrDistributeEvent", "venID": ven,
               "requestID": req, "events": built}
    return {"ok": True, "payload": payload, "event_count": len(built)}


def parse_events(payload: Any) -> Dict[str, Any]:
    """Parse an oadrDistributeEvent payload into compact events (offline)."""
    if not isinstance(payload, dict):
        return {"ok": False, "error": "payload must be a mapping"}
    if _text(payload.get("type"), 60) not in ("oadrDistributeEvent", ""):
        return {"ok": False, "error": "unsupported message type"}
    events = payload.get("events") or payload.get("oadrDistributeEvent", {}).get("events")
    if not isinstance(events, list):
        return {"ok": False, "error": "payload has no events list"}
    rows: List[Dict[str, Any]] = []
    for event in events[:MAX_EVENTS]:
        if not isinstance(event, dict):
            continue
        signals = event.get("signals") if isinstance(event.get("signals"), list) else []
        rows.append({
            "event_id": _text(event.get("event_id") or event.get("eventID"), 120),
            "start": _text(event.get("start") or event.get("startTime"), 40),
            "duration": _text(event.get("duration") or event.get("durationISO"), 40),
            "signals": [{"name": _text(s.get("name"), 40),
                         "value": _text(s.get("value"), 40),
                         "unit": _text(s.get("unit"), 40)}
                        for s in signals if isinstance(s, dict)][:10],
        })
    return {"ok": True, "ven_id": _text(payload.get("venID") or payload.get("ven_id"), 120),
            "count": len(rows), "events": rows}


def info() -> Dict[str, Any]:
    return {
        "number": 304,
        "name": "OpenLEADR (OpenADR 2.0b)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["distribute_event", "parse_events", "info"],
        "native_tools": ["oadr_event", "oadr_parse", "oadr_info"],
        "limits": {"max_events": MAX_EVENTS},
        "note": "independent message-contract implementation; Apache-2.0 code not copied",
    }


def tool_event(ven_id: str, request_id: str, events: Any) -> Dict[str, Any]:
    return distribute_event(ven_id, request_id, events)


def tool_parse(payload: Any) -> Dict[str, Any]:
    return parse_events(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "distribute_event", "parse_events", "info",
           "tool_event", "tool_parse", "tool_info"]

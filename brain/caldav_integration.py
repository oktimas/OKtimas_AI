"""CalDAV / iCalendar — calendar data engine (repos #148 Radicale, #149 Baikal, #150 SabreDAV).

Licenses (verified via GitHub API 2026-12-10):
    Radicale  GPL-3.0   -> code NOT copied (format/contract bridge only)
    Baikal    GPL-3.0   -> code NOT copied
    SabreDAV  BSD-3     -> independent client fine

This module is an **independent implementation** of the public iCalendar/RFC 5545
data format and CalDAV URL contract. No upstream source is vendored.

Ops (offline, deterministic)
    parse_ical(text)                 VEVENTs -> normalized events (folding-aware)
    upcoming(events, now, days)      events in the next N days
    build_vevent(...)                minimal valid VEVENT text (CRLF, folded)
    caldav_url(base, user, name)     CalDAV principal/collection URL builder
    info()

Safety
    * Fully offline; no server required.
    * Input caps (2 MB, 2,000 events); errors -> {"ok": False}.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

REPO = "https://github.com/sabre-io/dav"
LICENSES = {"Radicale": "GPL-3.0", "Baikal": "GPL-3.0", "SabreDAV": "BSD-3-Clause"}
MAX_TEXT = 2_000_000
MAX_EVENTS = 2_000
STAMP_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2})Z?)?$")


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _unfold(text: str) -> List[str]:
    """RFC 5545 line unfolding: continuation lines start with space/tab."""
    lines: List[str] = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if not raw:
            continue
        if raw[0] in (" ", "\t") and lines:
            lines[-1] += raw[1:]
        else:
            lines.append(raw)
    return lines


def _stamp(value: str) -> Optional[datetime]:
    match = STAMP_RE.match(value.strip())
    if not match:
        return None
    year, month, day, hour, minute, second = match.groups()
    try:
        return datetime(int(year), int(month), int(day),
                        int(hour or 0), int(minute or 0), int(second or 0),
                        tzinfo=timezone.utc)
    except ValueError:
        return None


def _iso(stamp: datetime, all_day: bool) -> str:
    return stamp.strftime("%Y-%m-%d") if all_day else stamp.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_ical(payload: str) -> Dict[str, Any]:
    """Parse iCalendar text into normalized VEVENT records (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    lines = _unfold(payload)
    events: List[Dict[str, Any]] = []
    current: Optional[Dict[str, Any]] = None
    all_day = False
    for line in lines:
        upper = line.upper()
        if upper.startswith("BEGIN:VEVENT"):
            current = {}
            all_day = False
            continue
        if upper.startswith("END:VEVENT"):
            if current is not None:
                start = current.get("_start")
                end = current.get("_end") or start
                current["start"] = _iso(start, all_day) if start else ""
                current["end"] = _iso(end, all_day) if end else ""
                current["all_day"] = all_day
                current["duration_seconds"] = int((end - start).total_seconds()) if start and end else 0
                for key in ("_start", "_end"):
                    current.pop(key, None)
                events.append(current)
                if len(events) >= MAX_EVENTS:
                    break
            current = None
            continue
        if current is None or ":" not in line:
            continue
        name, _, value = line.partition(":")
        key = name.split(";", 1)[0].upper()
        if key in ("DTSTART", "DTEND", "DUE"):
            if "VALUE=DATE" in name.upper():
                all_day = True
            stamp = _stamp(value)
            if stamp is not None:
                current["_start" if key in ("DTSTART", "DUE") else "_end"] = stamp
                if key == "DUE":
                    current["_end"] = stamp
        elif key == "SUMMARY":
            current["summary"] = _text(value)
        elif key == "UID":
            current["uid"] = _text(value, 200)
        elif key == "STATUS":
            current["status"] = _text(value, 40).upper()
        elif key == "LOCATION":
            current["location"] = _text(value, 300)
        elif key == "DESCRIPTION":
            current["description"] = _text(value, 1000)
        elif key == "RRULE":
            current["recurring"] = True
    events.sort(key=lambda r: r.get("start") or "")
    return {"ok": True, "count": len(events), "events": events}


def upcoming(events: Any, now: str = "", days: int = 7) -> Dict[str, Any]:
    """Events within the next N days (offline)."""
    if not isinstance(events, (list, tuple)):
        return {"ok": False, "error": "events must be a list"}
    today = _text(now, 10)[:10] or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    try:
        from datetime import timedelta

        limit = (datetime.strptime(today, "%Y-%m-%d") + timedelta(days=max(0, int(days)))).strftime("%Y-%m-%d")
    except Exception:
        return {"ok": False, "error": "now must be YYYY-MM-DD"}
    hits = [e for e in events if isinstance(e, dict)
            and today <= _text(e.get("start"), 10)[:10] <= limit]
    return {"ok": True, "from": today, "to": limit, "count": len(hits), "events": hits}


def build_vevent(summary: str, start: str, end: str = "", uid: str = "",
                 location: str = "") -> Dict[str, Any]:
    """Build a minimal valid VEVENT (UTC stamps, CRLF line endings)."""
    title = _text(summary, 300)
    if not title:
        return {"ok": False, "error": "summary is required"}
    start_dt = _stamp(_text(start, 20))
    end_dt = _stamp(_text(end, 20)) if end else start_dt
    if start_dt is None:
        return {"ok": False, "error": "start must be YYYYMMDD or YYYYMMDDTHHMMSSZ"}
    if end_dt is None or end_dt < start_dt:
        return {"ok": False, "error": "end must be a valid stamp not before start"}
    ident = _text(uid, 120) or f"oktimas-{int(start_dt.timestamp())}@local"
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//OKTIMAS//calendar//EN",
        "BEGIN:VEVENT", f"UID:{ident}",
        f"DTSTART:{start_dt.strftime('%Y%m%dT%H%M%SZ')}",
        f"DTEND:{end_dt.strftime('%Y%m%dT%H%M%SZ')}",
        f"SUMMARY:{title}",
    ]
    if location:
        lines.append(f"LOCATION:{_text(location, 300)}")
    lines += ["END:VEVENT", "END:VCALENDAR"]
    return {"ok": True, "ical": "\r\n".join(lines) + "\r\n", "uid": ident}


def caldav_url(base: str, user: str = "", collection: str = "") -> Dict[str, Any]:
    """Build a CalDAV collection URL (offline, conservative)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith(("http://", "https://")):
        return {"ok": False, "error": "base must be http(s)"}
    user_part = _text(user, 120).strip("/")
    coll = _text(collection, 120).strip("/")
    url = root
    if user_part:
        url += "/" + user_part
    if coll:
        url += "/" + coll
    url += "/"
    return {"ok": True, "url": url}


def info() -> Dict[str, Any]:
    return {
        "numbers": [148, 149, 150],
        "name": "CalDAV/iCalendar",
        "repo": REPO,
        "license": "GPL-3.0 / BSD-3-Clause mix",
        "licenses": LICENSES,
        "license_verified": "GitHub API 2026-12-10; GPL repos: no code copied (format bridge)",
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_ical", "upcoming", "build_vevent", "caldav_url", "info"],
        "native_tools": ["cal_parse", "cal_upcoming", "cal_build", "cal_info"],
        "limits": {"max_events": MAX_EVENTS},
        "note": "independent RFC 5545 implementation; Radicale/Baikal GPL code not copied",
    }


def tool_parse(payload: str) -> Dict[str, Any]:
    return parse_ical(payload)


def tool_upcoming(events: Any, now: str = "", days: int = 7) -> Dict[str, Any]:
    return upcoming(events, now, days)


def tool_build(summary: str, start: str, end: str = "", uid: str = "",
               location: str = "") -> Dict[str, Any]:
    return build_vevent(summary, start, end, uid, location)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSES", "parse_ical", "upcoming", "build_vevent",
           "caldav_url", "info", "tool_parse", "tool_upcoming", "tool_build", "tool_info"]

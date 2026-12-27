"""Timewarrior — interval time tracking, native OKTIMAS integration (repo #13).

Upstream: https://github.com/GothenburgBitFactory/timewarrior
License: **MIT** (verified via GitHub API 2026-12-10). Source is NOT vendored;
this module is an independent implementation of the timewarrior export contract.

Ops (offline, deterministic)
    parse_intervals(text)       `timew export` JSON -> intervals with durations
    totals_by_tag(intervals)    seconds per tag (sorted)
    gaps(intervals)             idle gaps between intervals
    info()

Safety
    * Fully offline; no `timew` binary needed.
    * Input caps (2 MB, 5,000 intervals); errors -> {"ok": False}.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

REPO = "https://github.com/GothenburgBitFactory/timewarrior"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-10)"
MAX_INTERVALS = 5_000
MAX_TEXT = 2_000_000
STAMP_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})Z$")


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _parse_stamp(value: Any) -> Optional[datetime]:
    match = STAMP_RE.match(_text(value, 20))
    if not match:
        return None
    try:
        return datetime(*[int(g) for g in match.groups()], tzinfo=timezone.utc)
    except ValueError:
        return None


def _iso(stamp: datetime) -> str:
    return stamp.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_intervals(payload: Any) -> Dict[str, Any]:
    """Parse `timew export` JSON into normalized intervals (offline)."""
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
        data = [data]
    if not isinstance(data, list):
        return {"ok": False, "error": "export must be a list of intervals"}
    intervals: List[Dict[str, Any]] = []
    skipped = 0
    for item in data[:MAX_INTERVALS]:
        if not isinstance(item, dict):
            skipped += 1
            continue
        start = _parse_stamp(item.get("start"))
        end = _parse_stamp(item.get("end"))
        if start is None or end is None or end < start:
            skipped += 1
            continue
        tags = item.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        intervals.append({
            "start": _iso(start), "end": _iso(end),
            "start_epoch": int(start.timestamp()), "end_epoch": int(end.timestamp()),
            "duration_seconds": int((end - start).total_seconds()),
            "tags": [_text(t, 80) for t in tags][:20],
            "annotation": _text(item.get("annotation"), 300),
        })
    intervals.sort(key=lambda r: r["start_epoch"])
    total = sum(r["duration_seconds"] for r in intervals)
    return {"ok": True, "count": len(intervals), "skipped": skipped,
            "total_seconds": total, "intervals": intervals}


def totals_by_tag(intervals: Any) -> Dict[str, Any]:
    """Aggregate duration per tag (untagged counted as '(untagged)')."""
    if not isinstance(intervals, (list, tuple)):
        return {"ok": False, "error": "intervals must be a list"}
    totals: Dict[str, int] = {}
    for item in intervals:
        if not isinstance(item, dict):
            continue
        seconds = int(item.get("duration_seconds") or 0)
        tags = item.get("tags") or ["(untagged)"]
        for tag in tags:
            name = _text(tag, 80) or "(untagged)"
            totals[name] = totals.get(name, 0) + seconds
    ordered = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    return {"ok": True, "totals": [{"tag": k, "seconds": v, "hours": round(v / 3600, 2)}
                                   for k, v in ordered],
            "tags": len(ordered)}


def gaps(intervals: Any, min_gap_seconds: int = 60) -> Dict[str, Any]:
    """Find idle gaps between sorted intervals (offline)."""
    if not isinstance(intervals, (list, tuple)):
        return {"ok": False, "error": "intervals must be a list"}
    rows = [r for r in intervals if isinstance(r, dict)]
    rows.sort(key=lambda r: int(r.get("start_epoch") or 0))
    found: List[Dict[str, Any]] = []
    for prev, nxt in zip(rows, rows[1:]):
        prev_end = int(prev.get("end_epoch") or 0)
        next_start = int(nxt.get("start_epoch") or 0)
        delta = next_start - prev_end
        if delta >= max(0, int(min_gap_seconds or 0)):
            found.append({"after": prev.get("end"), "before": nxt.get("start"),
                          "seconds": delta, "hours": round(delta / 3600, 2)})
    return {"ok": True, "gaps": found, "count": len(found),
            "total_gap_seconds": sum(g["seconds"] for g in found)}


def info() -> Dict[str, Any]:
    return {
        "number": 13,
        "name": "Timewarrior",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_intervals", "totals_by_tag", "gaps", "info"],
        "native_tools": ["timew_parse", "timew_totals", "timew_gaps", "timew_info"],
        "limits": {"max_intervals": MAX_INTERVALS},
        "note": "independent export-contract implementation; upstream code not copied",
    }


def tool_parse(payload: Any) -> Dict[str, Any]:
    return parse_intervals(payload)


def tool_totals(intervals: Any) -> Dict[str, Any]:
    return totals_by_tag(intervals)


def tool_gaps(intervals: Any, min_gap_seconds: int = 60) -> Dict[str, Any]:
    return gaps(intervals, min_gap_seconds)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_intervals", "totals_by_tag", "gaps", "info",
           "tool_parse", "tool_totals", "tool_gaps", "tool_info"]

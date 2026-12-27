"""OpenRepair Data — repair-event dataset (600-list #337).

Upstream: https://github.com/openrepair/data
License: **NO LICENSE DECLARED** (GitHub API license: null, 2026-12-21). No code
or dataset rows are copied; this module independently parses the public
**Open Repair Alliance CSV schema** (repair event records).

Ops (offline, deterministic)
    parse_events(csv_text)     repair events + repair-rate summary
    info()
"""

from __future__ import annotations

import csv
import io
import re
from typing import Any, Dict, List

REPO = "https://github.com/openrepair/data"
LICENSE = "none declared (GitHub license: null)"
LICENSE_VERIFIED = "GitHub API license: null (2026-12-21); independent CSV parser"
MAX_ROWS = 50_000
FIXED_STATUSES = ("fixed", "repairable", "end of life", "unknown")


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def parse_events(payload: str) -> Dict[str, Any]:
    """Parse an Open Repair Alliance CSV into events + repair rates (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    reader = csv.DictReader(io.StringIO(payload.lstrip("\ufeff")))
    if not reader.fieldnames:
        return {"ok": False, "error": "empty CSV"}
    fields = {_text(f, 60).lower(): f for f in reader.fieldnames}
    if "repair_status" not in fields:
        return {"ok": False, "error": "CSV needs a repair_status column"}
    events: List[Dict[str, Any]] = []
    fixed = repairable = eol = unknown = 0
    by_category: Dict[str, Dict[str, int]] = {}
    for index, row in enumerate(reader):
        if index >= MAX_ROWS:
            break
        status = _text(row.get(fields["repair_status"]), 40).lower()
        if status == "fixed":
            fixed += 1
        elif status == "repairable":
            repairable += 1
        elif status == "end of life":
            eol += 1
        else:
            unknown += 1
        category = _text(row.get(fields.get("category") or ""), 80) or "(unknown)"
        bucket = by_category.setdefault(category, {"fixed": 0, "repairable": 0,
                                                   "end_of_life": 0, "total": 0})
        bucket["total"] += 1
        if status == "fixed":
            bucket["fixed"] += 1
        elif status == "repairable":
            bucket["repairable"] += 1
        elif status == "end of life":
            bucket["end_of_life"] += 1
        events.append({
            "id": _text(row.get(fields.get("id") or ""), 80),
            "category": category,
            "product": _text(row.get(fields.get("product") or ""), 200),
            "repair_status": status,
            "event_date": _text(row.get(fields.get("event_date") or ""), 40),
            "country": _text(row.get(fields.get("country") or ""), 80),
        })
    if not events:
        return {"ok": False, "error": "no event rows found"}
    total = len(events)
    decided = fixed + repairable
    rows = []
    for category, bucket in sorted(by_category.items(),
                                   key=lambda kv: (-kv[1]["total"], kv[0]))[:30]:
        items = bucket["fixed"] + bucket["repairable"]
        rows.append({"category": category, "total": bucket["total"],
                     "fixed": bucket["fixed"], "repairable": bucket["repairable"],
                     "end_of_life": bucket["end_of_life"],
                     "repair_ready_rate": round(items / bucket["total"], 4)
                     if bucket["total"] else 0.0})
    return {"ok": True, "events": total, "fixed": fixed, "repairable": repairable,
            "end_of_life": eol, "unknown": unknown,
            "repair_rate": round(decided / total, 4) if total else 0.0,
            "by_category": rows, "sample": events[:20]}


def info() -> Dict[str, Any]:
    return {
        "number": 337,
        "name": "OpenRepair Data",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_events", "info"],
        "native_tools": ["openrepair_events", "openrepair_info"],
        "limits": {"max_rows": MAX_ROWS},
        "note": "independent CSV parser; no data rows or code copied",
    }


def tool_events(payload: str) -> Dict[str, Any]:
    return parse_events(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_events", "info", "tool_events", "tool_info"]

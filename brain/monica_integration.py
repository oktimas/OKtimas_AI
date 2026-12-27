"""Monica — personal CRM contract (repo #49).

Upstream: https://github.com/monicahq/monica
License: **AGPL-3.0** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module is an independent implementation of Monica's public contact
JSON contract and a birthday/reminder helper.

Ops (offline, deterministic)
    normalize_contact(contact)         contact JSON -> compact record
    birthdays_upcoming(contacts, now, days)   next birthdays
    info()

Safety
    * Fully offline; no server/token needed.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from datetime import date, datetime, timezone
from typing import Any, Dict, List

REPO = "https://github.com/monicahq/monica"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-10); no code copied"


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _date(value: Any) -> str:
    match = re.match(r"^(\d{4})-(\d{2})-(\d{2})", _text(value, 40))
    return f"{match.group(1)}-{match.group(2)}-{match.group(3)}" if match else ""


def normalize_contact(item: Any) -> Dict[str, Any]:
    """Normalize a Monica contact object (offline)."""
    if not isinstance(item, dict):
        raise ValueError("contact must be a mapping")
    info = item.get("information") if isinstance(item.get("information"), dict) else {}
    birth = item.get("birthday") if isinstance(item.get("birthday"), dict) else {}
    return {
        "id": item.get("id"),
        "first_name": _text(item.get("first_name") or info.get("first_name"), 120),
        "last_name": _text(item.get("last_name") or info.get("last_name"), 120),
        "nickname": _text(item.get("nickname"), 120),
        "email": _text(item.get("email") or info.get("email"), 200),
        "birthday": _date(item.get("birthdate") or birth.get("date")),
        "last_talked_to": _date(item.get("last_talked_to")),
        "company": _text(item.get("company") or info.get("company"), 200),
    }


def birthdays_upcoming(contacts: Any, now: str = "", days: int = 30) -> Dict[str, Any]:
    """Contacts whose birthday falls within the next N days (offline)."""
    if not isinstance(contacts, (list, tuple)):
        return {"ok": False, "error": "contacts must be a list"}
    today_s = _date(now) or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    try:
        today = date.fromisoformat(today_s)
        horizon_day = today.toordinal() + max(0, int(days))
    except Exception:
        return {"ok": False, "error": "now must be YYYY-MM-DD"}
    hits: List[Dict[str, Any]] = []
    for item in contacts:
        try:
            rec = normalize_contact(item)
        except Exception:
            continue
        bday = rec["birthday"]
        if not bday:
            continue
        try:
            month, day = int(bday[5:7]), int(bday[8:10])
            candidate = date(today.year, month, day)
        except Exception:
            continue
        if candidate < today:
            try:
                candidate = date(today.year + 1, month, day)
            except Exception:
                continue
        if candidate.toordinal() <= horizon_day:
            hits.append({"name": (rec["first_name"] + " " + rec["last_name"]).strip() or rec["nickname"],
                         "birthday": bday, "in_days": candidate.toordinal() - today.toordinal()})
    hits.sort(key=lambda r: r["in_days"])
    return {"ok": True, "today": today_s, "count": len(hits), "upcoming": hits[:100]}


def info() -> Dict[str, Any]:
    return {
        "number": 49,
        "name": "Monica",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["normalize_contact", "birthdays_upcoming", "info"],
        "native_tools": ["monica_contact", "monica_birthdays", "monica_info"],
        "note": "independent contact-contract implementation; AGPL code not copied",
    }


def tool_contact(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "contact": normalize_contact(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_birthdays(contacts: Any, now: str = "", days: int = 30) -> Dict[str, Any]:
    return birthdays_upcoming(contacts, now, days)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "normalize_contact", "birthdays_upcoming", "info",
           "tool_contact", "tool_birthdays", "tool_info"]

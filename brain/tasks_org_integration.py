"""Tasks.org — todo data (VTODO/iCalendar), native OKTIMAS integration (repo #162).

Upstream: https://github.com/tasks/tasks
License: **GPL-3.0** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module is an independent parser for the public iCalendar VTODO
format that Tasks.org exports/imports.

Ops (offline, deterministic)
    parse_vtodo(text)          VTODO blocks -> normalized tasks
    due_summary(tasks, now)    overdue / due today / completed counts
    info()

Safety
    * Fully offline; no Android app needed.
    * Input caps (2 MB, 2,000 tasks); errors -> {"ok": False}.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

REPO = "https://github.com/tasks/tasks"
LICENSE = "GPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-3.0 (2026-12-10); code not copied"
MAX_TEXT = 2_000_000
MAX_TASKS = 2_000
STAMP_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2})Z?)?")


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _date(value: str) -> str:
    match = STAMP_RE.match(_text(value, 20))
    return f"{match.group(1)}-{match.group(2)}-{match.group(3)}" if match else ""


def _unfold(text: str) -> List[str]:
    lines: List[str] = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if not raw:
            continue
        if raw[0] in (" ", "\t") and lines:
            lines[-1] += raw[1:]
        else:
            lines.append(raw)
    return lines


def parse_vtodo(payload: str) -> Dict[str, Any]:
    """Parse iCalendar VTODO text into normalized tasks (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    tasks: List[Dict[str, Any]] = []
    current: Optional[Dict[str, Any]] = None
    for line in _unfold(payload):
        upper = line.upper()
        if upper.startswith("BEGIN:VTODO"):
            current = {}
            continue
        if upper.startswith("END:VTODO"):
            if current is not None:
                tasks.append(current)
                if len(tasks) >= MAX_TASKS:
                    break
            current = None
            continue
        if current is None or ":" not in line:
            continue
        name, _, value = line.partition(":")
        key = name.split(";", 1)[0].upper()
        if key == "SUMMARY":
            current["summary"] = _text(value)
        elif key == "DUE":
            current["due"] = _date(value)
        elif key == "STATUS":
            current["status"] = _text(value, 40).upper()
        elif key == "PRIORITY":
            try:
                current["priority"] = int(value.strip())
            except Exception:
                current["priority"] = 0
        elif key == "CATEGORIES":
            current["categories"] = [_text(c, 80) for c in value.split(",") if c.strip()][:20]
        elif key == "UID":
            current["uid"] = _text(value, 200)
        elif key == "COMPLETED":
            current["completed"] = _text(value, 20)
    for task in tasks:
        task.setdefault("summary", "")
        task.setdefault("due", "")
        task.setdefault("status", "NEEDS-ACTION")
        task.setdefault("priority", 0)
        task.setdefault("categories", [])
    return {"ok": True, "count": len(tasks), "tasks": tasks}


def due_summary(tasks: Any, now: str = "") -> Dict[str, Any]:
    """Overdue / due-today / completed counts (offline)."""
    if not isinstance(tasks, (list, tuple)):
        return {"ok": False, "error": "tasks must be a list"}
    today = _text(now, 10)[:10] or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    overdue = due_today = completed = open_count = 0
    next_due = ""
    for task in tasks:
        if not isinstance(task, dict):
            continue
        status = _text(task.get("status"), 40).upper()
        if status == "COMPLETED" or task.get("completed"):
            completed += 1
            continue
        open_count += 1
        due = _text(task.get("due"), 10)[:10]
        if due:
            if due < today:
                overdue += 1
            elif due == today:
                due_today += 1
            if due >= today and (not next_due or due < next_due):
                next_due = due
    return {"ok": True, "today": today, "open": open_count, "completed": completed,
            "overdue": overdue, "due_today": due_today, "next_due": next_due}


def info() -> Dict[str, Any]:
    return {
        "number": 162,
        "name": "Tasks.org",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_vtodo", "due_summary", "info"],
        "native_tools": ["tasks_parse", "tasks_due", "tasks_info"],
        "note": "independent VTODO parser; GPL-3.0 code not copied",
    }


def tool_parse(payload: str) -> Dict[str, Any]:
    return parse_vtodo(payload)


def tool_due(tasks: Any, now: str = "") -> Dict[str, Any]:
    return due_summary(tasks, now)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_vtodo", "due_summary", "info",
           "tool_parse", "tool_due", "tool_info"]

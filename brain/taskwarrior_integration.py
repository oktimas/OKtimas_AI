"""Taskwarrior — task data engine, native OKTIMAS integration (repo #12).

Upstream: https://github.com/GothenburgBitFactory/taskwarrior
License: **MIT** (verified via GitHub API 2026-12-10). Source is NOT vendored;
this module is an independent implementation of the taskwarrior JSON contract.

Ops (offline, deterministic)
    parse_export(text)                 `task export` JSON -> normalized tasks
    filter_tasks(tasks, ...)           status/project/tag/due filters
    stats(tasks, now)                  counts + overdue + next due
    info()

Safety
    * Fully offline; no shell, no `task` binary needed.
    * Input caps (2 MB JSON, 5,000 tasks); errors -> {"ok": False}.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

REPO = "https://github.com/GothenburgBitFactory/taskwarrior"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-10)"
MAX_TASKS = 5_000
MAX_TEXT = 2_000_000
DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})")
COMPACT_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})")


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _date(value: Any) -> str:
    """Normalise taskwarrior dates: '20240110T090000Z' or '2024-01-10' -> '2024-01-10'."""
    text = _text(value, 40)
    match = DATE_RE.match(text) or COMPACT_RE.match(text)
    return f"{match.group(1)}-{match.group(2)}-{match.group(3)}" if match else ""


def _normalize(task: Dict[str, Any], index: int) -> Dict[str, Any]:
    tags = task.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]
    return {
        "index": index,
        "uuid": _text(task.get("uuid"), 40),
        "id": task.get("id"),
        "description": _text(task.get("description"), 500),
        "status": _text(task.get("status") or "pending", 20).lower(),
        "project": _text(task.get("project"), 120),
        "tags": [_text(t, 60) for t in tags][:20],
        "priority": _text(task.get("priority"), 4),
        "due": _date(task.get("due")),
        "entry": _date(task.get("entry")),
        "end": _date(task.get("end")),
        "urgency": round(float(task.get("urgency") or 0), 3),
        "annotations": len(task.get("annotations") or []),
    }


def parse_export(payload: Any) -> Dict[str, Any]:
    """Parse `task export` JSON (string or already-decoded list)."""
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
        return {"ok": False, "error": "export must be a list of tasks"}
    tasks: List[Dict[str, Any]] = []
    for index, item in enumerate(data[:MAX_TASKS]):
        if isinstance(item, dict):
            tasks.append(_normalize(item, index))
    return {"ok": True, "count": len(tasks), "tasks": tasks}


def filter_tasks(tasks: Any, status: str = "", project: str = "",
                 tag: str = "", due_before: str = "", limit: int = 100) -> Dict[str, Any]:
    """Filter normalized tasks by status/project/tag/due date (offline)."""
    if not isinstance(tasks, (list, tuple)):
        return {"ok": False, "error": "tasks must be a list"}
    status_n = _text(status, 20).lower()
    project_n = _text(project, 120).casefold()
    tag_n = _text(tag, 60).casefold()
    due_n = _date(due_before)
    hits: List[Dict[str, Any]] = []
    for task in tasks:
        if not isinstance(task, dict):
            continue
        if status_n and _text(task.get("status"), 20).lower() != status_n:
            continue
        if project_n and project_n not in _text(task.get("project"), 120).casefold():
            continue
        if tag_n and tag_n not in {_text(t, 60).casefold() for t in task.get("tags") or []}:
            continue
        if due_n:
            due = _text(task.get("due"), 20)
            if not due or due > due_n:
                continue
        hits.append(task)
        if len(hits) >= max(1, min(int(limit or 100), 1000)):
            break
    return {"ok": True, "count": len(hits), "tasks": hits}


def stats(tasks: Any, now: str = "") -> Dict[str, Any]:
    """Summary counts, overdue list and next due date (offline)."""
    if not isinstance(tasks, (list, tuple)):
        return {"ok": False, "error": "tasks must be a list"}
    today = _date(now) or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    by_status: Dict[str, int] = {}
    by_project: Dict[str, int] = {}
    by_priority: Dict[str, int] = {}
    overdue = 0
    next_due = ""
    pending = 0
    for task in tasks:
        if not isinstance(task, dict):
            continue
        status = _text(task.get("status") or "pending", 20).lower()
        by_status[status] = by_status.get(status, 0) + 1
        project = _text(task.get("project"), 120) or "(none)"
        by_project[project] = by_project.get(project, 0) + 1
        priority = _text(task.get("priority"), 4) or "-"
        by_priority[priority] = by_priority.get(priority, 0) + 1
        due = _text(task.get("due"), 20)
        if status == "pending":
            pending += 1
            if due and due < today:
                overdue += 1
            if due and (not next_due or due < next_due):
                next_due = due
    return {"ok": True, "total": len(tasks), "pending": pending,
            "overdue": overdue, "next_due": next_due, "today": today,
            "by_status": by_status, "by_project": by_project,
            "by_priority": by_priority}


def info() -> Dict[str, Any]:
    return {
        "number": 12,
        "name": "Taskwarrior",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_export", "filter_tasks", "stats", "info"],
        "native_tools": ["task_parse", "task_filter", "task_stats", "task_info"],
        "limits": {"max_tasks": MAX_TASKS},
        "note": "independent JSON-contract implementation; upstream code not copied",
    }


def tool_parse(payload: Any) -> Dict[str, Any]:
    return parse_export(payload)


def tool_filter(tasks: Any, status: str = "", project: str = "", tag: str = "",
                due_before: str = "", limit: int = 100) -> Dict[str, Any]:
    return filter_tasks(tasks, status, project, tag, due_before, limit)


def tool_stats(tasks: Any, now: str = "") -> Dict[str, Any]:
    return stats(tasks, now)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_export", "filter_tasks", "stats", "info",
           "tool_parse", "tool_filter", "tool_stats", "tool_info"]

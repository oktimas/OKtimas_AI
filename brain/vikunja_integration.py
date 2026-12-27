"""Vikunja — task API contract, native OKTIMAS integration (repo #161).

Upstream: https://github.com/go-vikunja/vikunja
License: **AGPL-3.0** (verified via GitHub API 2026-12-10). No upstream code is
copied or linked; this module is an independent implementation of Vikunja's
public REST task contract (request/response payloads). AGPL note is recorded.

Ops (offline, deterministic)
    normalize_task(task)        API task -> compact record
    build_task(title, ...)      create-task payload for POST /api/v1/projects/{id}/tasks
    filter_tasks(tasks, ...)    done/project/due filters
    api_url(base, path)         REST URL builder (no network)
    info()

Safety
    * Fully offline; network calls are the caller's decision (not done here).
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

REPO = "https://github.com/go-vikunja/vikunja"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-10); no code copied"


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _date(value: Any) -> str:
    text = _text(value, 40)
    match = re.match(r"^(\d{4}-\d{2}-\d{2})", text)
    return match.group(1) if match else ""


def normalize_task(task: Any) -> Dict[str, Any]:
    """Normalize a Vikunja API task object (offline)."""
    if not isinstance(task, dict):
        raise ValueError("task must be a mapping")
    labels = task.get("labels") or []
    names = []
    for label in labels:
        if isinstance(label, dict) and label.get("title"):
            names.append(_text(label["title"], 80))
        elif isinstance(label, str):
            names.append(_text(label, 80))
    return {
        "id": task.get("id"),
        "title": _text(task.get("title"), 500),
        "description": _text(task.get("description"), 1000),
        "done": bool(task.get("done")),
        "due_date": _date(task.get("due_date")),
        "priority": int(task.get("priority") or 0),
        "project_id": task.get("project_id"),
        "labels": names[:20],
        "percent_done": round(float(task.get("percent_done") or 0), 3),
    }


def build_task(title: str, due_date: str = "", priority: int = 0,
               description: str = "", project_id: Any = None) -> Dict[str, Any]:
    """Build a create-task payload for the Vikunja REST API (offline)."""
    name = _text(title, 500)
    if not name:
        return {"ok": False, "error": "title is required"}
    payload: Dict[str, Any] = {"title": name}
    if due_date:
        day = _date(due_date)
        if not day:
            return {"ok": False, "error": "due_date must be YYYY-MM-DD"}
        payload["due_date"] = f"{day}T00:00:00Z"
    if description:
        payload["description"] = _text(description, 4000)
    try:
        level = int(priority or 0)
    except Exception:
        return {"ok": False, "error": "priority must be an integer"}
    if level:
        payload["priority"] = max(0, min(level, 5))
    if project_id is not None:
        payload["project_id"] = project_id
    return {"ok": True, "payload": payload,
            "endpoint": f"/api/v1/projects/{project_id}/tasks" if project_id else "/api/v1/tasks"}


def filter_tasks(tasks: Any, done: Optional[bool] = None, project_id: Any = None,
                 due_before: str = "", limit: int = 100) -> Dict[str, Any]:
    """Filter tasks by done/project/due date (offline)."""
    if not isinstance(tasks, (list, tuple)):
        return {"ok": False, "error": "tasks must be a list"}
    due_cap = _date(due_before)
    hits: List[Dict[str, Any]] = []
    for task in tasks:
        try:
            rec = normalize_task(task)
        except Exception:
            continue
        if done is not None and rec["done"] is not bool(done):
            continue
        if project_id is not None and rec["project_id"] != project_id:
            continue
        if due_cap:
            due = rec["due_date"]
            if not due or due > due_cap:
                continue
        hits.append(rec)
        if len(hits) >= max(1, min(int(limit or 100), 1000)):
            break
    return {"ok": True, "count": len(hits), "tasks": hits}


def api_url(base: str, path: str = "/api/v1/tasks") -> Dict[str, Any]:
    """Build a Vikunja API URL (offline)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith(("http://", "https://")):
        return {"ok": False, "error": "base must be http(s)"}
    route = _text(path, 300)
    if not route.startswith("/"):
        return {"ok": False, "error": "path must start with /"}
    return {"ok": True, "url": root + route}


def info() -> Dict[str, Any]:
    return {
        "number": 161,
        "name": "Vikunja",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["normalize_task", "build_task", "filter_tasks", "api_url", "info"],
        "native_tools": ["vikunja_normalize", "vikunja_build", "vikunja_filter", "vikunja_info"],
        "note": "independent REST-contract implementation; AGPL code not copied/linked",
    }


def tool_normalize(task: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "task": normalize_task(task)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_build(title: str, due_date: str = "", priority: int = 0,
               description: str = "", project_id: Any = None) -> Dict[str, Any]:
    return build_task(title, due_date, priority, description, project_id)


def tool_filter(tasks: Any, done: Any = None, project_id: Any = None,
                due_before: str = "", limit: int = 100) -> Dict[str, Any]:
    flag = None if done is None else bool(done)
    return filter_tasks(tasks, flag, project_id, due_before, limit)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "normalize_task", "build_task", "filter_tasks",
           "api_url", "info", "tool_normalize", "tool_build", "tool_filter", "tool_info"]

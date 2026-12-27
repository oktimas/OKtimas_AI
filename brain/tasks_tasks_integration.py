"""tasks/tasks integration for OKTIMAS.

tasks/tasks (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tasks/tasks

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TASKS_TASKS_URL',)
_TASKS_TASKS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TASKS_TASKS_ENDPOINT = _val
        break
_TASKS_TASKS_AVAILABLE = bool(_TASKS_TASKS_ENDPOINT)
_TASKS_TASKS_IMPORT_ERROR = None if _TASKS_TASKS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tasks/tasks adapter"
)


_logger = logging.getLogger("oktimas.tasks_tasks")


def is_tasks_tasks_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TASKS_TASKS_AVAILABLE


def tasks_tasks_memory_add(text: str, namespace: str = "tasks_tasks") -> str:
    """Store a note in the OKTIMAS memory layer under the tasks/tasks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tasks_tasks_memory_search(query: str, namespace: str = "tasks_tasks", k: int = 3) -> list:
    """Search OKTIMAS memory for tasks/tasks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tasks_tasks_get_info() -> dict:
    """Return tasks/tasks integration info for discovery/registry."""
    return {
        "name": "tasks/tasks",
        "repo": "https://github.com/tasks/tasks",
        "license": "unverified",
        "kind": "adapter",
        "available": _TASKS_TASKS_AVAILABLE,
        "load_error": _TASKS_TASKS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tasks_tasks_available",
            "tasks_tasks_memory_add",
            "tasks_tasks_memory_search",
        ],
    }


__all__ = [
    "is_tasks_tasks_available",
    "tasks_tasks_memory_add",
    "tasks_tasks_memory_search",
    "tasks_tasks_get_info",
]

if _TASKS_TASKS_AVAILABLE:
    _logger.info("tasks/tasks adapter configured")
else:
    _logger.debug("tasks/tasks adapter not configured")

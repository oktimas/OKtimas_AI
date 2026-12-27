"""Task Master integration for OKTIMAS.

Task Master (unverified) [621] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eyaltoledano/claude-task-master

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TASK_MASTER_URL',)
_TASK_MASTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TASK_MASTER_ENDPOINT = _val
        break
_TASK_MASTER_AVAILABLE = bool(_TASK_MASTER_ENDPOINT)
_TASK_MASTER_IMPORT_ERROR = None if _TASK_MASTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Task Master adapter"
)


_logger = logging.getLogger("oktimas.task_master")


def is_task_master_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TASK_MASTER_AVAILABLE


def task_master_memory_add(text: str, namespace: str = "task_master") -> str:
    """Store a note in the OKTIMAS memory layer under the Task Master namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def task_master_memory_search(query: str, namespace: str = "task_master", k: int = 3) -> list:
    """Search OKTIMAS memory for Task Master notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def task_master_get_info() -> dict:
    """Return Task Master integration info for discovery/registry."""
    return {
        "name": "Task Master",
        "repo": "https://github.com/eyaltoledano/claude-task-master",
        "license": "unverified",
        "kind": "adapter",
        "available": _TASK_MASTER_AVAILABLE,
        "load_error": _TASK_MASTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_task_master_available",
            "task_master_memory_add",
            "task_master_memory_search",
        ],
    }


__all__ = [
    "is_task_master_available",
    "task_master_memory_add",
    "task_master_memory_search",
    "task_master_get_info",
]

if _TASK_MASTER_AVAILABLE:
    _logger.info("Task Master adapter configured")
else:
    _logger.debug("Task Master adapter not configured")

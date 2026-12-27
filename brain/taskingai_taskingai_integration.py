"""TaskingAI integration for OKTIMAS.

TaskingAI (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/taskingai/taskingai

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TASKINGAI_TASKINGAI_URL',)
_TASKINGAI_TASKINGAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TASKINGAI_TASKINGAI_ENDPOINT = _val
        break
_TASKINGAI_TASKINGAI_AVAILABLE = bool(_TASKINGAI_TASKINGAI_ENDPOINT)
_TASKINGAI_TASKINGAI_IMPORT_ERROR = None if _TASKINGAI_TASKINGAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TaskingAI adapter"
)


_logger = logging.getLogger("oktimas.taskingai_taskingai")


def is_taskingai_taskingai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TASKINGAI_TASKINGAI_AVAILABLE


def taskingai_taskingai_memory_add(text: str, namespace: str = "taskingai_taskingai") -> str:
    """Store a note in the OKTIMAS memory layer under the TaskingAI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def taskingai_taskingai_memory_search(query: str, namespace: str = "taskingai_taskingai", k: int = 3) -> list:
    """Search OKTIMAS memory for TaskingAI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def taskingai_taskingai_get_info() -> dict:
    """Return TaskingAI integration info for discovery/registry."""
    return {
        "name": "TaskingAI",
        "repo": "https://github.com/taskingai/taskingai",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _TASKINGAI_TASKINGAI_AVAILABLE,
        "load_error": _TASKINGAI_TASKINGAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_taskingai_taskingai_available",
            "taskingai_taskingai_memory_add",
            "taskingai_taskingai_memory_search",
        ],
    }


__all__ = [
    "is_taskingai_taskingai_available",
    "taskingai_taskingai_memory_add",
    "taskingai_taskingai_memory_search",
    "taskingai_taskingai_get_info",
]

if _TASKINGAI_TASKINGAI_AVAILABLE:
    _logger.info("TaskingAI adapter configured")
else:
    _logger.debug("TaskingAI adapter not configured")

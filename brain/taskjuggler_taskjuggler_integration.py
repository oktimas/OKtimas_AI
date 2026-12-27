"""taskjuggler/TaskJuggler integration for OKTIMAS.

taskjuggler/TaskJuggler (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/taskjuggler/TaskJuggler

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TASKJUGGLER_TASKJUGGLER_URL',)
_TASKJUGGLER_TASKJUGGLER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TASKJUGGLER_TASKJUGGLER_ENDPOINT = _val
        break
_TASKJUGGLER_TASKJUGGLER_AVAILABLE = bool(_TASKJUGGLER_TASKJUGGLER_ENDPOINT)
_TASKJUGGLER_TASKJUGGLER_IMPORT_ERROR = None if _TASKJUGGLER_TASKJUGGLER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the taskjuggler/TaskJuggler adapter"
)


_logger = logging.getLogger("oktimas.taskjuggler_taskjuggler")


def is_taskjuggler_taskjuggler_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TASKJUGGLER_TASKJUGGLER_AVAILABLE


def taskjuggler_taskjuggler_memory_add(text: str, namespace: str = "taskjuggler_taskjuggler") -> str:
    """Store a note in the OKTIMAS memory layer under the taskjuggler/TaskJuggler namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def taskjuggler_taskjuggler_memory_search(query: str, namespace: str = "taskjuggler_taskjuggler", k: int = 3) -> list:
    """Search OKTIMAS memory for taskjuggler/TaskJuggler notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def taskjuggler_taskjuggler_get_info() -> dict:
    """Return taskjuggler/TaskJuggler integration info for discovery/registry."""
    return {
        "name": "taskjuggler/TaskJuggler",
        "repo": "https://github.com/taskjuggler/TaskJuggler",
        "license": "unverified",
        "kind": "adapter",
        "available": _TASKJUGGLER_TASKJUGGLER_AVAILABLE,
        "load_error": _TASKJUGGLER_TASKJUGGLER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_taskjuggler_taskjuggler_available",
            "taskjuggler_taskjuggler_memory_add",
            "taskjuggler_taskjuggler_memory_search",
        ],
    }


__all__ = [
    "is_taskjuggler_taskjuggler_available",
    "taskjuggler_taskjuggler_memory_add",
    "taskjuggler_taskjuggler_memory_search",
    "taskjuggler_taskjuggler_get_info",
]

if _TASKJUGGLER_TASKJUGGLER_AVAILABLE:
    _logger.info("taskjuggler/TaskJuggler adapter configured")
else:
    _logger.debug("taskjuggler/TaskJuggler adapter not configured")

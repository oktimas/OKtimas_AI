"""Taskosaur integration for OKTIMAS.

Taskosaur (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Taskosaur/Taskosaur

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TASKOSAUR_URL',)
_TASKOSAUR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TASKOSAUR_ENDPOINT = _val
        break
_TASKOSAUR_AVAILABLE = bool(_TASKOSAUR_ENDPOINT)
_TASKOSAUR_IMPORT_ERROR = None if _TASKOSAUR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Taskosaur adapter"
)


_logger = logging.getLogger("oktimas.taskosaur")


def is_taskosaur_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TASKOSAUR_AVAILABLE


def taskosaur_memory_add(text: str, namespace: str = "taskosaur") -> str:
    """Store a note in the OKTIMAS memory layer under the Taskosaur namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def taskosaur_memory_search(query: str, namespace: str = "taskosaur", k: int = 3) -> list:
    """Search OKTIMAS memory for Taskosaur notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def taskosaur_get_info() -> dict:
    """Return Taskosaur integration info for discovery/registry."""
    return {
        "name": "Taskosaur",
        "repo": "https://github.com/Taskosaur/Taskosaur",
        "license": "unverified",
        "kind": "adapter",
        "available": _TASKOSAUR_AVAILABLE,
        "load_error": _TASKOSAUR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_taskosaur_available",
            "taskosaur_memory_add",
            "taskosaur_memory_search",
        ],
    }


__all__ = [
    "is_taskosaur_available",
    "taskosaur_memory_add",
    "taskosaur_memory_search",
    "taskosaur_get_info",
]

if _TASKOSAUR_AVAILABLE:
    _logger.info("Taskosaur adapter configured")
else:
    _logger.debug("Taskosaur adapter not configured")

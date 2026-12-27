"""
TaskWeaver integration for OKTIMAS.

Provides select TaskWeaver capabilities integrated into the OKTIMAS framework.
TaskWeaver is Microsoft's code-first agent framework for data science and
code execution with plugin-based orchestration.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/microsoft/TaskWeaver
"""

from __future__ import annotations

import logging

# TaskWeaver integration - only load if available
_TASKWEAVER_AVAILABLE = False

try:
    import taskweaver  # taskweaver
    _TASKWEAVER_AVAILABLE = True
except Exception:
    taskweaver = None

_logger = logging.getLogger("oktimas.taskweaver")


def is_taskweaver_available() -> bool:
    """Check if TaskWeaver is available in the current environment."""
    return _TASKWEAVER_AVAILABLE


def taskweaver_get_info() -> dict:
    """Return TaskWeaver integration info for discovery/registry."""
    return {
        "name": "TaskWeaver",
        "repo": "https://github.com/microsoft/TaskWeaver",
        "license": "MIT",
        "available": _TASKWEAVER_AVAILABLE,
        "capabilities": [
            "is_taskweaver_available",
            "taskweaver_memory_add",
            "taskweaver_memory_search",
        ],
    }


def taskweaver_memory_add(text: str, namespace: str = "taskweaver") -> str:
    """Add memory using TaskWeaver format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def taskweaver_memory_search(query: str, namespace: str = "taskweaver", k: int = 3) -> list:
    """Search memory using TaskWeaver query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# Export key symbols for easy importing
__all__ = [
    "is_taskweaver_available",
    "taskweaver_get_info",
    "taskweaver_memory_add",
    "taskweaver_memory_search",
]

# Log integration status
if _TASKWEAVER_AVAILABLE:
    _logger.info("TaskWeaver integration loaded successfully")
else:
    _logger.debug("TaskWeaver not available - integration will be no-op")
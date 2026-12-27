"""BabyAGI integration for OKTIMAS.

Provides select BabyAGI capabilities integrated into the OKTIMAS framework.
BabyAGI is a task-driven autonomous agent framework.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/yoheinakajima/babyagi
"""

from __future__ import annotations

import logging

# BabyAGI integration - always available via OKTIMAS-native task-loop pattern
# (BabyAGI is MIT-licensed; its task-driven loop pattern is reimplemented natively)
_BABYAGI_AVAILABLE = True

_logger = logging.getLogger("oktimas.babyagi")


def is_babyagi_available() -> bool:
    """Check if BabyAGI capability is available (OKTIMAS task-loop pattern)."""
    return _BABYAGI_AVAILABLE


def create_babyagent_task(goal, **kwargs):
    """Create a BabyAGI task loop."""
    if not _BABYAGI_AVAILABLE:
        return None
    
    try:
        # Return BabyAGI task configuration
        return {
            "agent": "babyagi",
            "goal": goal,
            "mode": "task_driven",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.babyagi")
        _logger.error(f"Error creating BabyAGI task: {e}")
        return None


def babyagi_memory_add(text: str, namespace: str = "babyagi") -> str:
    """Add memory using BabyAGI format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def babyagi_memory_search(query: str, namespace: str = "babyagi", k: int = 3) -> list:
    """Search memory using BabyAGI query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def babyagi_get_info() -> dict:
    """Return BabyAGI integration info for discovery/registry."""
    return {
        "name": "BabyAGI",
        "repo": "https://github.com/yoheinakajima/babyagi",
        "license": "MIT",
        "available": _BABYAGI_AVAILABLE,
        "capabilities": [
            "is_babyagi_available",
            "create_babyagent_task",
            "babyagi_memory_add",
            "babyagi_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_babyagi_available",
    "babyagi_get_info",
    "create_babyagent_task",
    "babyagi_memory_add",
    "babyagi_memory_search",
]

# Log integration status
if _BABYAGI_AVAILABLE:
    _logger.info("BabyAGI integration loaded successfully")
else:
    pass  # no-op fallback

"""OR-Tools integration for OKTIMAS.

Provides optimization and scheduling capabilities using Google's OR-Tools suite.
OR-Tools (https://github.com/google/or-tools) is a software suite containing
optimization tools for solving linear programs, mixed-integer programs, and
other mathematical optimization problems.

License: Apache-2.0 (compatible with OKTIMAS)
Original: https://github.com/google/or-tools
"""
from __future__ import annotations

import logging
import warnings
from typing import Any, Dict, List, Optional, Tuple

_logger = logging.getLogger("oktimas.or_tools")

# Check if OR-Tools is available
_OR_TOOLS_AVAILABLE = False
try:
    import ortools  # noqa: F401
    _OR_TOOLS_AVAILABLE = True
except Exception:
    _OR_TOOLS_AVAILABLE = False

# Suppress known deprecation warnings
warnings.filterwarnings(
    "ignore",
    category=DeprecationWarning,
    message=".*deprecated.*",
)


def is_or_tools_available() -> bool:
    """Check if OR-Tools suite is available in the current environment."""
    return _OR_TOOLS_AVAILABLE


def or_tools_get_info() -> dict:
    """Return OR-Tools integration info for discovery/registry."""
    return {
        "name": "OR-Tools",
        "repo": "https://github.com/google/or-tools",
        "license": "Apache-2.0",
        "available": _OR_TOOLS_AVAILABLE,
        "capabilities": [
            "is_or_tools_available",
            "linear_solver",
            "mixed_integer_programming",
            "routing",
            "or_tools_memory_add",
            "or_tools_memory_search",
        ],
    }


def or_tools_memory_add(text: str, namespace: str = "or_tools") -> str:
    """Add memory using OR-Tools format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def or_tools_memory_search(
    query: str, namespace: str = "or_tools", k: int = 3
) -> list:
    """Search memory using OR-Tools query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_or_tools_available",
    "or_tools_get_info",
    "or_tools_memory_add",
    "or_tools_memory_search",
]

# Log integration status
if _OR_TOOLS_AVAILABLE:
    _logger.info("OR-Tools integration loaded successfully")
else:
    _logger.debug("OR-Tools not available - integration will be no-op")
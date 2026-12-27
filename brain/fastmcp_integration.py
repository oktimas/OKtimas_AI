"""FastMCP integration for OKTIMAS.

Provides FastMCP capabilities integrated into the OKTIMAS framework.
Fast Pythonic MCP server framework

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/jlowin/fastmcp
"""

from __future__ import annotations

import logging
import os

# FastMCP integration - only load if available
_FASTMCP_AVAILABLE = False
_FASTMCP_IMPORT_ERROR = None
try:
    import fastmcp
    _FASTMCP_AVAILABLE = True
    _FASTMCP_IMPORT_ERROR = None
except Exception as exc:
    _FASTMCP_AVAILABLE = False
    _FASTMCP_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.fastmcp")


def is_fastmcp_available() -> bool:
    """Check if FastMCP is available in the current environment."""
    return _FASTMCP_AVAILABLE


def fastmcp_memory_add(text: str, namespace: str = "fastmcp") -> str:
    """Add memory using FastMCP namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastmcp_memory_search(query: str, namespace: str = "fastmcp", k: int = 3) -> list:
    """Search memory using FastMCP query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastmcp_get_info() -> dict:
    """Return FastMCP integration info for discovery/registry."""
    info = {
        "name": "FastMCP",
        "repo": "https://github.com/jlowin/fastmcp",
        "license": "Apache-2.0",
        "available": _FASTMCP_AVAILABLE,
        "load_error": _FASTMCP_IMPORT_ERROR,
        "capabilities": [
            "is_fastmcp_available",
            "fastmcp_memory_add",
            "fastmcp_memory_search",
        ],
    }

    return info


__all__ = [
    "is_fastmcp_available",
    "fastmcp_memory_add",
    "fastmcp_memory_search",
    "fastmcp_get_info",
]

if _FASTMCP_AVAILABLE:
    _logger.info("FastMCP integration loaded successfully")
else:
    _logger.debug("FastMCP not available - integration will be no-op")

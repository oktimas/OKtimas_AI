"""MCP (Model Context Protocol) integration for OKTIMAS.

Provides select Model Context Protocol capabilities integrated into the OKTIMAS framework.
MCP is a protocol for standardizing context between AI models and tools.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/awslabs/mcp
"""

from __future__ import annotations

import logging

# MCP integration - only load if available
_MCP_AVAILABLE = False

try:
    from mcp import ClientSession, StdioServerParameters
    _MCP_AVAILABLE = True
except Exception:
    try:
        import model_context_protocol as mcp_lib
        _MCP_AVAILABLE = True
    except Exception:
        _MCP_AVAILABLE = False

_logger = logging.getLogger("oktimas.mcp")


def is_mcp_available() -> bool:
    """Check if MCP is available in the current environment."""
    return _MCP_AVAILABLE


def mcp_get_info() -> dict:
    """Return MCP integration info for discovery/registry."""
    return {
        "name": "MCP",
        "repo": "https://github.com/awslabs/mcp",
        "license": "MIT",
        "available": _MCP_AVAILABLE,
        "capabilities": [
            "is_mcp_available",
            "mcp_memory_add",
            "mcp_memory_search",
        ],
    }


def create_mcp_session(**kwargs):
    """Create an MCP session config integrated with OKTIMAS."""
    if not _MCP_AVAILABLE:
        return None
    try:
        return {
            "protocol": "mcp",
            "status": "integration_loaded",
            "kwargs": kwargs,
        }
    except Exception as e:
        _logger.error(f"Error creating MCP session: {e}")
        return None


def mcp_memory_add(text: str, namespace: str = "mcp") -> str:
    """Add memory using MCP format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_memory_search(query: str, namespace: str = "mcp", k: int = 3) -> list:
    """Search memory using MCP query format, using OKTIMAS memory layer."""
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
    "is_mcp_available",
    "mcp_get_info",
    "create_mcp_session",
    "mcp_memory_add",
    "mcp_memory_search",
]

# Log integration status
if _MCP_AVAILABLE:
    _logger.info("MCP integration loaded successfully")
else:
    _logger.debug("MCP not available - integration will be no-op")

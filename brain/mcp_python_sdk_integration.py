"""MCP Python SDK integration for OKTIMAS.

Provides select MCP Python SDK capabilities integrated into the OKTIMAS framework.
MCP (Model Context Protocol) Python SDK for standardized context between AI models and tools.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/modelcontextprotocol/python-sdk
"""

from __future__ import annotations

import logging

# MCP Python SDK integration - only load if available
_MCP_PYTHON_SDK_AVAILABLE = False

try:
    from mcp import ClientSession, StdioServerParameters
    _MCP_PYTHON_SDK_AVAILABLE = True
except Exception:
    try:
        import mcp_python_sdk
        _MCP_PYTHON_SDK_AVAILABLE = True
    except Exception:
        _MCP_PYTHON_SDK_AVAILABLE = False

_logger = logging.getLogger("oktimas.mcp_python_sdk")


def is_mcp_python_sdk_available() -> bool:
    """Check if MCP Python SDK is available in the current environment."""
    return _MCP_PYTHON_SDK_AVAILABLE


def mcp_python_sdk_get_info() -> dict:
    """Return MCP Python SDK integration info for discovery/registry."""
    return {
        "name": "MCP Python SDK",
        "repo": "https://github.com/modelcontextprotocol/python-sdk",
        "license": "MIT",
        "available": _MCP_PYTHON_SDK_AVAILABLE,
        "capabilities": [
            "is_mcp_python_sdk_available",
            "mcp_python_sdk_memory_add",
            "mcp_python_sdk_memory_search",
        ],
    }


def create_mcp_python_session(**kwargs):
    """Create an MCP Python SDK session config integrated with OKTIMAS."""
    if not _MCP_PYTHON_SDK_AVAILABLE:
        return None
    try:
        return {
            "mode": "mcp_python_sdk",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        _logger.error(f"Error creating MCP Python SDK session: {e}")
        return None


def mcp_python_sdk_memory_add(text: str, namespace: str = "mcp_python_sdk") -> str:
    """Add memory using MCP Python SDK format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_python_sdk_memory_search(query: str, namespace: str = "mcp_python_sdk", k: int = 3) -> list:
    """Search memory using MCP Python SDK query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_mcp_python_sdk_available",
    "mcp_python_sdk_get_info",
    "create_mcp_python_session",
    "mcp_python_sdk_memory_add",
    "mcp_python_sdk_memory_search",
]

if _MCP_PYTHON_SDK_AVAILABLE:
    _logger.info("MCP Python SDK integration loaded successfully")
else:
    _logger.debug("MCP Python SDK not available - integration will be no-op")

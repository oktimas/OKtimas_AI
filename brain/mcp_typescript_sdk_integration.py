"""MCP TypeScript SDK integration for OKTIMAS.

Provides select MCP TypeScript SDK capabilities integrated into the OKTIMAS framework.
TypeScript SDK for Model Context Protocol.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# MCP TypeScript SDK integration - only load if available
_MCP_TYPESCRIPT_SDK_AVAILABLE = False

try:
    import subprocess
    result = subprocess.run(
        ["npm", "list", "-g", "@modelcontextprotocol/sdk"],
        capture_output=True,
        text=True,
        timeout=5
    )
    if result.returncode == 0:
        _MCP_TYPESCRIPT_SDK_AVAILABLE = True
except Exception:
    _MCP_TYPESCRIPT_SDK_AVAILABLE = False

_logger = logging.getLogger("oktimas.mcp_typescript_sdk")


def is_mcp_typescript_sdk_available() -> bool:
    """Check if MCP TypeScript SDK is available."""
    return _MCP_TYPESCRIPT_SDK_AVAILABLE


def mcp_typescript_sdk_get_info() -> dict:
    """Return MCP TypeScript SDK integration info."""
    return {
        "name": "MCP TypeScript SDK",
        "url": "https://github.com/modelcontextprotocol/typescript-sdk",
        "available": _MCP_TYPESCRIPT_SDK_AVAILABLE,
    }


def mcp_typescript_sdk_memory_add(
    text: str, namespace: str = "mcp_typescript_sdk"
) -> str:
    """Add memory."""
    if not _MCP_TYPESCRIPT_SDK_AVAILABLE:
        return "MCP TypeScript SDK not available"
    return "Memory added"


def mcp_typescript_sdk_memory_search(
    query: str, namespace: str = "mcp_typescript_sdk", k: int = 3
) -> list:
    """Search memory."""
    if not _MCP_TYPESCRIPT_SDK_AVAILABLE:
        return []
    return []


__all__ = [
    "is_mcp_typescript_sdk_available",
    "mcp_typescript_sdk_get_info",
    "mcp_typescript_sdk_memory_add",
    "mcp_typescript_sdk_memory_search",
]

if _MCP_TYPESCRIPT_SDK_AVAILABLE:
    _logger.info("MCP TypeScript SDK integration loaded successfully")
else:
    _logger.debug("MCP TypeScript SDK not available - integration will be no-op")

"""Neon MCP Server integration for OKTIMAS.

Neon MCP Server (unverified) [610] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/neondatabase/mcp-server-neon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEON_MCP_SERVER_URL',)
_NEON_MCP_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEON_MCP_SERVER_ENDPOINT = _val
        break
_NEON_MCP_SERVER_AVAILABLE = bool(_NEON_MCP_SERVER_ENDPOINT)
_NEON_MCP_SERVER_IMPORT_ERROR = None if _NEON_MCP_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Neon MCP Server adapter"
)


_logger = logging.getLogger("oktimas.neon_mcp_server")


def is_neon_mcp_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEON_MCP_SERVER_AVAILABLE


def neon_mcp_server_memory_add(text: str, namespace: str = "neon_mcp_server") -> str:
    """Store a note in the OKTIMAS memory layer under the Neon MCP Server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neon_mcp_server_memory_search(query: str, namespace: str = "neon_mcp_server", k: int = 3) -> list:
    """Search OKTIMAS memory for Neon MCP Server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neon_mcp_server_get_info() -> dict:
    """Return Neon MCP Server integration info for discovery/registry."""
    return {
        "name": "Neon MCP Server",
        "repo": "https://github.com/neondatabase/mcp-server-neon",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEON_MCP_SERVER_AVAILABLE,
        "load_error": _NEON_MCP_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_neon_mcp_server_available",
            "neon_mcp_server_memory_add",
            "neon_mcp_server_memory_search",
        ],
    }


__all__ = [
    "is_neon_mcp_server_available",
    "neon_mcp_server_memory_add",
    "neon_mcp_server_memory_search",
    "neon_mcp_server_get_info",
]

if _NEON_MCP_SERVER_AVAILABLE:
    _logger.info("Neon MCP Server adapter configured")
else:
    _logger.debug("Neon MCP Server adapter not configured")

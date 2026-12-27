"""Qdrant MCP Server integration for OKTIMAS.

Qdrant MCP Server (unverified) [611] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qdrant/mcp-server-qdrant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QDRANT_MCP_SERVER_URL',)
_QDRANT_MCP_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QDRANT_MCP_SERVER_ENDPOINT = _val
        break
_QDRANT_MCP_SERVER_AVAILABLE = bool(_QDRANT_MCP_SERVER_ENDPOINT)
_QDRANT_MCP_SERVER_IMPORT_ERROR = None if _QDRANT_MCP_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qdrant MCP Server adapter"
)


_logger = logging.getLogger("oktimas.qdrant_mcp_server")


def is_qdrant_mcp_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QDRANT_MCP_SERVER_AVAILABLE


def qdrant_mcp_server_memory_add(text: str, namespace: str = "qdrant_mcp_server") -> str:
    """Store a note in the OKTIMAS memory layer under the Qdrant MCP Server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qdrant_mcp_server_memory_search(query: str, namespace: str = "qdrant_mcp_server", k: int = 3) -> list:
    """Search OKTIMAS memory for Qdrant MCP Server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qdrant_mcp_server_get_info() -> dict:
    """Return Qdrant MCP Server integration info for discovery/registry."""
    return {
        "name": "Qdrant MCP Server",
        "repo": "https://github.com/qdrant/mcp-server-qdrant",
        "license": "unverified",
        "kind": "adapter",
        "available": _QDRANT_MCP_SERVER_AVAILABLE,
        "load_error": _QDRANT_MCP_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qdrant_mcp_server_available",
            "qdrant_mcp_server_memory_add",
            "qdrant_mcp_server_memory_search",
        ],
    }


__all__ = [
    "is_qdrant_mcp_server_available",
    "qdrant_mcp_server_memory_add",
    "qdrant_mcp_server_memory_search",
    "qdrant_mcp_server_get_info",
]

if _QDRANT_MCP_SERVER_AVAILABLE:
    _logger.info("Qdrant MCP Server adapter configured")
else:
    _logger.debug("Qdrant MCP Server adapter not configured")

"""memory-mcp-server integration for OKTIMAS.

memory-mcp-server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/okooo5km/memory-mcp-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMORY_MCP_SERVER_URL',)
_MEMORY_MCP_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMORY_MCP_SERVER_ENDPOINT = _val
        break
_MEMORY_MCP_SERVER_AVAILABLE = bool(_MEMORY_MCP_SERVER_ENDPOINT)
_MEMORY_MCP_SERVER_IMPORT_ERROR = None if _MEMORY_MCP_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the memory-mcp-server adapter"
)


_logger = logging.getLogger("oktimas.memory_mcp_server")


def is_memory_mcp_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMORY_MCP_SERVER_AVAILABLE


def memory_mcp_server_memory_add(text: str, namespace: str = "memory_mcp_server") -> str:
    """Store a note in the OKTIMAS memory layer under the memory-mcp-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memory_mcp_server_memory_search(query: str, namespace: str = "memory_mcp_server", k: int = 3) -> list:
    """Search OKTIMAS memory for memory-mcp-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memory_mcp_server_get_info() -> dict:
    """Return memory-mcp-server integration info for discovery/registry."""
    return {
        "name": "memory-mcp-server",
        "repo": "https://github.com/okooo5km/memory-mcp-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMORY_MCP_SERVER_AVAILABLE,
        "load_error": _MEMORY_MCP_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memory_mcp_server_available",
            "memory_mcp_server_memory_add",
            "memory_mcp_server_memory_search",
        ],
    }


__all__ = [
    "is_memory_mcp_server_available",
    "memory_mcp_server_memory_add",
    "memory_mcp_server_memory_search",
    "memory_mcp_server_get_info",
]

if _MEMORY_MCP_SERVER_AVAILABLE:
    _logger.info("memory-mcp-server adapter configured")
else:
    _logger.debug("memory-mcp-server adapter not configured")

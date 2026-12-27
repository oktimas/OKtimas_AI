"""Exa MCP Server integration for OKTIMAS.

Exa MCP Server (unverified) [601] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/exa-labs/exa-mcp-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EXA_MCP_SERVER_URL',)
_EXA_MCP_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXA_MCP_SERVER_ENDPOINT = _val
        break
_EXA_MCP_SERVER_AVAILABLE = bool(_EXA_MCP_SERVER_ENDPOINT)
_EXA_MCP_SERVER_IMPORT_ERROR = None if _EXA_MCP_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Exa MCP Server adapter"
)


_logger = logging.getLogger("oktimas.exa_mcp_server")


def is_exa_mcp_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXA_MCP_SERVER_AVAILABLE


def exa_mcp_server_memory_add(text: str, namespace: str = "exa_mcp_server") -> str:
    """Store a note in the OKTIMAS memory layer under the Exa MCP Server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def exa_mcp_server_memory_search(query: str, namespace: str = "exa_mcp_server", k: int = 3) -> list:
    """Search OKTIMAS memory for Exa MCP Server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def exa_mcp_server_get_info() -> dict:
    """Return Exa MCP Server integration info for discovery/registry."""
    return {
        "name": "Exa MCP Server",
        "repo": "https://github.com/exa-labs/exa-mcp-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXA_MCP_SERVER_AVAILABLE,
        "load_error": _EXA_MCP_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_exa_mcp_server_available",
            "exa_mcp_server_memory_add",
            "exa_mcp_server_memory_search",
        ],
    }


__all__ = [
    "is_exa_mcp_server_available",
    "exa_mcp_server_memory_add",
    "exa_mcp_server_memory_search",
    "exa_mcp_server_get_info",
]

if _EXA_MCP_SERVER_AVAILABLE:
    _logger.info("Exa MCP Server adapter configured")
else:
    _logger.debug("Exa MCP Server adapter not configured")

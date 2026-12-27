"""mcp-remote integration for OKTIMAS.

mcp-remote (unverified) [589] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/punkpeye/mcp-remote

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_REMOTE_URL',)
_MCP_REMOTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_REMOTE_ENDPOINT = _val
        break
_MCP_REMOTE_AVAILABLE = bool(_MCP_REMOTE_ENDPOINT)
_MCP_REMOTE_IMPORT_ERROR = None if _MCP_REMOTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-remote adapter"
)


_logger = logging.getLogger("oktimas.mcp_remote")


def is_mcp_remote_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_REMOTE_AVAILABLE


def mcp_remote_memory_add(text: str, namespace: str = "mcp_remote") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-remote namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_remote_memory_search(query: str, namespace: str = "mcp_remote", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-remote notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_remote_get_info() -> dict:
    """Return mcp-remote integration info for discovery/registry."""
    return {
        "name": "mcp-remote",
        "repo": "https://github.com/punkpeye/mcp-remote",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCP_REMOTE_AVAILABLE,
        "load_error": _MCP_REMOTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_remote_available",
            "mcp_remote_memory_add",
            "mcp_remote_memory_search",
        ],
    }


__all__ = [
    "is_mcp_remote_available",
    "mcp_remote_memory_add",
    "mcp_remote_memory_search",
    "mcp_remote_get_info",
]

if _MCP_REMOTE_AVAILABLE:
    _logger.info("mcp-remote adapter configured")
else:
    _logger.debug("mcp-remote adapter not configured")

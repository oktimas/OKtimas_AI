"""Unreal MCP integration for OKTIMAS.

Unreal MCP (unverified) [614] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chongdashu/unreal-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNREAL_MCP_URL',)
_UNREAL_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNREAL_MCP_ENDPOINT = _val
        break
_UNREAL_MCP_AVAILABLE = bool(_UNREAL_MCP_ENDPOINT)
_UNREAL_MCP_IMPORT_ERROR = None if _UNREAL_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Unreal MCP adapter"
)


_logger = logging.getLogger("oktimas.unreal_mcp")


def is_unreal_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNREAL_MCP_AVAILABLE


def unreal_mcp_memory_add(text: str, namespace: str = "unreal_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Unreal MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unreal_mcp_memory_search(query: str, namespace: str = "unreal_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Unreal MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unreal_mcp_get_info() -> dict:
    """Return Unreal MCP integration info for discovery/registry."""
    return {
        "name": "Unreal MCP",
        "repo": "https://github.com/chongdashu/unreal-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNREAL_MCP_AVAILABLE,
        "load_error": _UNREAL_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unreal_mcp_available",
            "unreal_mcp_memory_add",
            "unreal_mcp_memory_search",
        ],
    }


__all__ = [
    "is_unreal_mcp_available",
    "unreal_mcp_memory_add",
    "unreal_mcp_memory_search",
    "unreal_mcp_get_info",
]

if _UNREAL_MCP_AVAILABLE:
    _logger.info("Unreal MCP adapter configured")
else:
    _logger.debug("Unreal MCP adapter not configured")
